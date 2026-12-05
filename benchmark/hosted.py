"""Run frozen EbayBench model lanes and build the confirmatory frame from official archives."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
from urllib import request
from urllib.parse import urlsplit

from infer import ROOT, atomic_text, packed, sha
from predict import prompt

RUNS = ROOT / "runs"
DEEPSEEK = (
    "deepseek-ai/DeepSeek-V4.1-Flash-1017",
    "https://aryankhattar5--ep-ebaybench-deepseek-flash-server.us-west.modal.direct/v1/chat/completions",
)
EXTRA_MODELS = {
    "kimi": ("moonshotai/Kimi-K3.1-Pro",
             "https://aryankhattar5--ep-ebaybench-kimi-pro-server.us-west.modal.direct/v1/chat/completions"),
    "glm": ("zai-org/GLM-5.3-Flash",
            "https://aryankhattar5--ep-ebaybench-glm-flash-server.us-west.modal.direct/v1/chat/completions"),
}
ORIGIN = "https://back.nber.org/appendix/w24306/bargaining/"
THREAD_HASH = "f6faeb797a8ed2f0c84d0e3c6e9b82f0ad2bd971df354d57c902b478e757dee9"
SHARD = 60


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(4 << 20), b""):
            h.update(block)
    return h.hexdigest()


def rows(path):
    with path.open() as src:
        yield from (json.loads(s) for s in src if s.strip())


def stamp(obj):
    return dict(
        **obj,
        utc=datetime.now(timezone.utc).isoformat(),
        github_run_id=os.getenv("GITHUB_RUN_ID"),
        github_run_attempt=os.getenv("GITHUB_RUN_ATTEMPT"),
        github_sha=os.getenv("GITHUB_SHA"),
    )


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_text(path, json.dumps(data, indent=2, sort_keys=True) + "\n")


def get_lanes(cohort):
    family = "deadline" if cohort in ("deadline", "stage20") else cohort
    folder = RUNS / family
    frozen = folder / "frame"
    manifest = json.loads((frozen / "manifest.json").read_text())
    file = frozen / "requests.jsonl"
    if digest(file) != manifest["frozen_sha256"][file.name]:
        raise ValueError("Frozen request digest mismatch")
    audit = json.loads((folder / "frame_audit.json").read_text())
    if (
        audit["verified_prompt_hashes"] != manifest["requests"]
        or audit["frozen_source_sha256"] != manifest["frozen_sha256"]
    ):
        raise ValueError("Independent audit receipt inconsistent with frame")
    by_id = {r["request"]: r for r in rows(file)}
    if len(by_id) != manifest["requests"]:
        raise ValueError("Non-unique frame IDs")
    if family == "deadline":
        stage = (folder / "stage20_requests.txt").read_text().splitlines()
        extension = (folder / "extension95_requests.txt").read_text().splitlines()
        if (
            len(stage) != 180
            or len(extension) != 855
            or len(set(stage + extension)) != 1035
            or set(stage + extension) != set(by_id)
        ):
            raise ValueError("Unexpected deadline request partition")
        lanes = [("stage20", stage)] + ([("extension95", extension)] if cohort == "deadline" else [])
    else:
        if family == "full" and (manifest["sellers"], manifest["offers"], manifest["requests"]) != (
            2000,
            6000,
            21000,
        ):
            raise ValueError("Unconfirmed full sample")
        lanes = [(family, list(by_id))]
    return (
        family,
        manifest["frozen_sha256"][file.name],
        [
            (f"{lane}-{i//SHARD:04d}", [by_id[rid] for rid in ids[i : i + SHARD]])
            for lane, ids in lanes
            for i in range(0, len(ids), SHARD)
        ],
    )


def model_info(task):
    if task == "deepseek":
        return DEEPSEEK
    if task in EXTRA_MODELS:
        return EXTRA_MODELS[task]
    model, endpoint = os.environ.get("QWEN_MODEL_ID", ""), os.environ.get("QWEN_MODEL_URL", "")
    url = urlsplit(endpoint)
    if (
        not model
        or model.lower() == "auto"
        or url.scheme != "https"
        or not url.hostname
        or not url.path.endswith("/chat/completions")
        or url.query
        or url.username
        or url.password
    ):
        raise ValueError(
            "Set QWEN_MODEL_ID and QWEN_MODEL_URL to the exact deployment and full HTTPS chat/completions URL."
        )
    return model, endpoint


def recorded(folder, batch, model, endpoint, output_cap=1024, output_mode=None):
    file = folder / "predictions.jsonl"
    if not file.exists():
        return 0
    settings = json.loads((folder / "settings.json").read_text())
    required = dict(
        model=model,
        endpoint=endpoint,
        provider="modal",
        temperature=0.0,
        max_output_tokens=output_cap,
        effort=None,
        json_object=False,
        output_mode=output_mode,
    )
    if any(settings.get(k) != v for k, v in required.items()):
        raise ValueError(f"Frozen provider settings differ in {folder}")
    expected = {r["request"]: sha(prompt(r)) for r in batch}
    if settings["prompt_set_sha256"] != sha(packed(list(expected.items()))):
        raise ValueError(f"Frozen requests differ in {folder}")
    seen = set()
    for r in rows(file):
        rid = r["request"]
        if (
            r.get("model") != model
            or r.get("prompt_sha256") != expected.get(rid)
            or rid not in expected
            or rid in seen
            or r.get("config_sha256") != sha(packed(settings))
            or r.get("kind") not in ("valid", "invalid")
            or not isinstance(r.get("provider_body"), str)
        ):
            raise ValueError(f"Inconsistent response in {file}: {rid}")
        seen.add(rid)
    return len(seen)


def inference(task, cohort, check):
    model, endpoint = model_info(task)
    family, frame_hash, chunks = get_lanes(cohort)
    location = RUNS / "hosted" / task / family
    terminals = {name: recorded(location / name, batch, model, endpoint) for name, batch in chunks}
    total = sum(len(batch) for _, batch in chunks)
    info = dict(
        task=task,
        cohort=cohort,
        model=model,
        endpoint=endpoint,
        frame_sha256=frame_hash,
        planned=total,
        shards=len(chunks),
    )

    def report(phase):
        status = stamp(
            dict(
                **info,
                phase=phase,
                terminal=sum(terminals.values()),
                outstanding=total - sum(terminals.values()),
            )
        )
        print(packed(status), flush=True)
        if not check:
            save(location / (cohort + "-status.json"), status)

    report("check" if check else "starting")
    if check:
        return
    if not os.environ.get("MODAL_MODEL_KEY"):
        raise ValueError("Missing GitHub Actions secret MODAL_MODEL_KEY")
    try:
        with tempfile.TemporaryDirectory() as temp:
            for name, batch in chunks:
                if terminals[name] == len(batch):
                    continue
                folder = location / name
                source = Path(temp) / (name + ".jsonl")
                source.write_text("".join(packed(r) + "\n" for r in batch))
                cmd = [
                    sys.executable,
                    "-u",
                    str(ROOT / "benchmark/infer.py"),
                    "--requests",
                    str(source),
                    "--out",
                    str(folder),
                    "--provider",
                    "modal",
                    "--endpoint",
                    endpoint,
                    "--model",
                    model,
                    "--jobs",
                    "12",
                    "--rpm",
                    "150",
                    "--max-output-tokens",
                    "1024",
                    "--temperature",
                    "0",
                    "--timeout",
                    "120",
                    "--export-seconds",
                    "10",
                ]
                try:
                    if not sum(terminals.values()):
                        subprocess.run(cmd + ["--limit", "1", "--jobs", "1"], check=True)
                    subprocess.run(cmd, check=True)
                finally:
                    terminals[name] = recorded(folder, batch, model, endpoint)
                    report("collecting")
                if terminals[name] != len(batch):
                    raise ValueError(f"Incomplete shard {name}")
        report("complete")
    except BaseException:
        report("interrupted")
        raise


def download(directory, name, expected_hash=None):
    dest = directory / name
    url = ORIGIN + name
    partial = dest.with_suffix(".part")
    total = None
    failures = 0
    while not dest.exists():
        offset = partial.stat().st_size if partial.exists() else 0
        headers = {"User-Agent": "EbayBench-Research/1.0", "Accept-Encoding": "identity"}
        if offset:
            headers["Range"] = f"bytes={offset}-"
        try:
            with request.urlopen(request.Request(url, headers=headers), timeout=90) as resp:
                final_url = urlsplit(resp.geturl())
                if final_url.scheme != "https" or final_url.hostname not in (
                    "back.nber.org",
                    "www.nber.org",
                    "data.nber.org",
                ):
                    raise ValueError("Unexpected archive redirect")
                if resp.status == 206:
                    match = re.fullmatch(
                        r"bytes (\d+)-(\d+)/(\d+)", resp.headers.get("Content-Range", "")
                    )
                    if not match or int(match[1]) != offset:
                        raise ValueError("Source returned a different byte range than requested")
                    start, end, advertised = map(int, match.groups())
                    if end < start or end >= advertised or (total is not None and advertised != total):
                        raise ValueError("Inconsistent Content-Range in source")
                    total = advertised
                    response_end = end + 1
                elif resp.status == 200:
                    offset = 0
                    total = (
                        int(resp.headers["Content-Length"])
                        if resp.headers.get("Content-Length")
                        else None
                    )
                    response_end = total
                else:
                    raise ValueError(f"Unexpected HTTP {resp.status}")
                with partial.open("ab" if offset else "wb") as out:
                    while True:
                        block = resp.read(1 << 20)
                        if not block:
                            break
                        out.write(block)
                current = partial.stat().st_size
                if response_end is not None and current != response_end:
                    raise OSError(f"Download incomplete at {current}/{response_end}")
                if current <= offset:
                    raise OSError("Archive transfer made no progress")
                if total is None or current == total:
                    partial.replace(dest)
                failures = 0
        except (OSError, TimeoutError) as exc:
            failures += 1
            if failures >= 5:
                raise RuntimeError(
                    f"Official archive transfer failed for {name} at byte {offset}: {exc}"
                ) from exc
            time.sleep(2**failures)
    subprocess.run(["gzip", "-t", str(dest)], check=True)
    result = dict(
        url=url, compressed_bytes=dest.stat().st_size, sha256=digest(dest), gzip_crc_verified=True
    )
    if expected_hash and result["sha256"] != expected_hash:
        raise ValueError(f"SHA-256 mismatch for {name}")
    print(packed(result), flush=True)
    return result


def build(check):
    target = RUNS / "full"
    plan = dict(
        source=ORIGIN,
        seller_sampling="fixed 1 in 10, seed 24306",
        standard=1500,
        deep=500,
        previous_test_sellers={"deadline": 115, "expanded": 978},
        retained_prior_pilot_exclusions=True,
    )
    for family, number in plan["previous_test_sellers"].items():
        manifest = json.loads((RUNS / family / "frame/manifest.json").read_text())
        if manifest["sellers"] != number:
            raise ValueError(f"Unexpected seller count in previous frame {family}")
    if check:
        print(packed(plan))
        return
    receipt = target / "hosted-build.json"
    if (target / "frame_audit.json").exists():
        get_lanes("full")
        print("Previously frozen, independently audited full frame already exists.", flush=True)
        return
    save(receipt, stamp(dict(plan=plan, phase="downloading")))
    # Raw compressed files and temporary SQLite stay on the worker; Git tracks
    # only the derived frames and independent audit receipts.
    cache = ROOT / "cache/hosted"
    cache.mkdir(parents=True, exist_ok=True)
    names = ["anon_bo_lists.csv.gz", "anon_bo_threads.csv.gz"]
    archives = {}
    try:
        with ThreadPoolExecutor(2) as pool:
            futures = {
                n: pool.submit(download, cache, n, THREAD_HASH if n == names[1] else None) for n in names
            }
            for n, f in futures.items():
                archives[n] = f.result()
        save(receipt, stamp(dict(plan=plan, phase="indexing", archives=archives)))
        source = ["--listings", str(cache / names[0]), "--threads", str(cache / names[1])]
        subprocess.run(
            [
                sys.executable,
                "-u",
                str(ROOT / "benchmark/frame.py"),
                "--kind",
                "full",
                *source,
                "--output",
                str(target),
                "--cache",
                str(cache / "full-seller-tenth.sqlite"),
                "--seller-modulus",
                "10",
                "--exclude-previous-frame",
                str(RUNS / "deadline/frame"),
                "--exclude-previous-frame",
                str(RUNS / "expanded/frame"),
            ],
            check=True,
        )
        save(receipt, stamp(dict(plan=plan, phase="verifying", archives=archives)))
        subprocess.run(
            [
                sys.executable,
                "-u",
                str(ROOT / "benchmark/audit_frame.py"),
                str(target / "frame"),
                *source,
                "--output",
                str(target / "frame_audit.json"),
            ],
            check=True,
        )
        get_lanes("full")
        status = json.loads((target / "status.json").read_text())
        status.update(full_frame_frozen=True, phase="frame_verified", seller_sampling_modulus=10)
        save(target / "status.json", status)
        save(receipt, stamp(dict(plan=plan, phase="verified", archives=archives)))
    except BaseException as exc:
        save(receipt, stamp(dict(plan=plan, phase="failed", archives=archives, error=str(exc))))
        raise


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("task", choices=("build-frame", "deepseek", "qwen", *EXTRA_MODELS))
    ap.add_argument("cohort", choices=("stage20", "deadline", "expanded", "full"))
    ap.add_argument(
        "--check", action="store_true", help="Verify the local plan without network access or writes."
    )
    args = ap.parse_args()
    if args.task == "build-frame":
        build(args.check)
    else:
        inference(args.task, args.cohort, args.check)
