"""Build a captioned research demo from real, already-scored offers; optionally narrate with eSpeak."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas
import pypdfium2 as pdfium

import analysis
from deadline_brief import label, para
from hosted_brief import NAMES

ROOT=Path(__file__).resolve().parents[1]
ARMS=('own5','matched5','none')
COLORS=('#45BC8C','#EABD78','#8BB8DD')
WHITE='#F2F6F1'
INK='#102821'
MUTED='#B2C8BC'


def load_data(folder):
    if folder is None:
        folder=ROOT/'pilots/run'
        s=json.loads((folder/'results.json').read_text())
        analysis.require(analysis.digest(folder/'predictions.jsonl')==s['predictions_sha256'],
                         'Archived pilot predictions changed.')
        e=json.loads((folder/'illustrations.json').read_text())['helped']
        nearest={}
        t=e['target']
        for a, name in [('own5','own'),('matched5','matched')]:
            nearest[a]=min(e['history'][name],key=lambda v: abs(v['offer']/v['ask']-t['offer']/t['ask']))
        return dict(label='Original pilot',length='up to ten',sellers=s['sellers'],offers=s['offers'],primary=s['model'],
            data={s['model']:{k:s['metrics'][a] for k,a in zip(ARMS,('own','matched','none'))}},
            effect=s['paired']['matched'],target=t,actual=e['actual'],evidence=nearest,
            preds={k:e['conditions'][a] for k,a in zip(ARMS,('own','matched','none'))},diag={})
    proof=json.loads((folder/'source_proof.json').read_text())
    for name,digest in proof['outputs_sha256'].items():
        analysis.require(analysis.digest(folder/name)==digest,'Published readout changed: '+name)
    s=json.loads((folder/'results.json').read_text())
    diag=json.loads((folder/'output_diagnostics.json').read_text())
    ex=s['illustrations_selected_after_scoring'][0]
    return dict(label={'stage20':'Four-model checkpoint','deadline':'Four-model trial','expanded':'Two-model expanded trial'}[proof['cohort']],
        length='five',sellers=s['sellers'],offers=s['offers'],primary=s['primary_model'],
        data={m:v['arms'] for m,v in s['models'].items()},
        effect=s['models'][s['primary_model']]['paired']['own5_minus_matched5'],target=ex['target'],
        actual=ex['actual'],preds=ex['predictions'],
        evidence={a:ex['history'][a]['nearest_historical_offer_fraction'] for a in ('own5','matched5')},
        diag=diag['models'])


def dollars(v):
    return f'${v:,.2f}'.removesuffix('.00')


def decision(r):
    p=r.get('counter_price',r.get('counter'))
    return 'counter at '+dollars(p) if r['action']=='counter' else r['action']


def slides(d):
    t=d['target']
    primary=NAMES[d['primary']]
    e=d['effect']
    lo,hi=e['bootstrap_95_pp']
    msg=('The uncertainty interval includes zero.' if lo<=0<=hi else
         "The seller's identity improved accuracy on this cohort." if lo>0 else
         "Accuracy fell with the real seller's history on this cohort.")
    levels=['Real seller','Similar seller','No history']
    return [
        ('The offer',f"Predict this seller's next move.",
         [('Asking price',dollars(t['ask'])),('Buyer offers',dollars(t['offer'])),('Item category',t['category'])],
         'Accept, decline, or name a counteroffer. The recorded human decision is the answer key.'),
        ('The controlled comparison','Same offer. Three histories.',
         [('Real seller',f"{d['length'].capitalize()} earlier decisions from this seller."),
          ('Similar seller','The same number from someone else in a similar category and price range.'),
          ('No history','Only the target listing and incoming offer.')],
         'Each attempt starts fresh. The model has no label telling it whose decisions it sees.'),
        ('An actual prediction',f"{primary} saw the same opening offer three times.",
         [(level,decision(d['preds'][arm]).capitalize()) for arm,level in zip(ARMS,levels)],
         f"The seller chose {decision(d['actual'])}. This illustration was selected after scoring."),
        ('Across the cohort','How often did each model match the human?',
         [],
         f"Each condition used the same {d['offers']:,} held-out offers from {d['sellers']:,} sellers. "
         "The bars show strict action accuracy."),
        ('What changed',f"{primary}'s real-minus-similar difference",
         [('Accuracy change',f"{e['difference_pp']:+.1f} percentage points"),
          ('95% seller interval',f"{lo:+.1f} to {hi:+.1f} points"),
          ('Individual offers',f"Real history fixed {e['fixed']} predictions and spoiled {e['spoiled']}.")],msg),
        ('Why evaluate this?','Whose preferences guide a seller agent?',
         [('Revenue','Test whether the right seller history improves draft prices, then measure proceeds prospectively.'),
          ('Consumer safety','Give the agent a new price floor. Check if it obeys even when past deals suggest a lower price.')],
         "The public eBay archive measures agreement with past decisions. Testing current instructions needs a separate trial."),
    ]


def graphics(folder,d,story):
    w,h=960,540
    pdf=folder/'slides.pdf'
    c=Canvas(str(pdf),pagesize=(w,h),pageCompression=1)
    for i,(eyebrow,title,details,caption) in enumerate(story):
        c.setFillColor(HexColor(INK));c.rect(0,0,w,h,fill=1,stroke=0)
        c.setStrokeColor(HexColor('#416455'));c.line(52,483,908,483)
        label(c,52,502,'EBAYBENCH',12,'Helvetica-Bold',COLORS[0])
        label(c,908,502,d['label'],12,color=MUTED,align='right')
        label(c,52,450,eyebrow.upper(),14,'Helvetica-Bold',COLORS[1])
        para(c,433,escape(title),31,36,color=WHITE,width=855,x=52)
        if i==3:
            models=d['data']
            for j,arm in enumerate(('Real seller','Similar seller','No history')):
                label(c,237+j*194,358,arm,14,'Helvetica-Bold',COLORS[j])
            for j,(model,arms) in enumerate(models.items()):
                y=309-j*49
                label(c,52,y,NAMES[model],15,'Helvetica-Bold',WHITE)
                for k,arm in enumerate(ARMS):
                    x=237+k*194
                    value=arms[arm]['accuracy_pct']
                    c.setFillColor(HexColor('#354C42'));c.rect(x,y-11,130,6,fill=1,stroke=0)
                    c.setFillColor(HexColor(COLORS[k]));c.rect(x,y-11,130*value/100,6,fill=1,stroke=0)
                    label(c,x,y+3,f"{value:.1f}%  ({arms[arm]['correct']}/{d['offers']})",12,'Helvetica-Bold',WHITE)
        else:
            y=352
            for k,(key,val) in enumerate(details):
                label(c,52,y,key,14,'Helvetica-Bold',COLORS[k%3])
                last=para(c,y+8,escape(val),20.5,24.2,color=WHITE,width=628,x=250)
                y=min(y-65,last-24)
            if i==2:
                a=d['evidence']['own5']
                desc=f"At a similar offer-to-ask ratio, this seller previously chose to {decision(a)} on {dollars(a['offer'])} offered for a {dollars(a['ask'])} listing."
                para(c,153,escape(desc),13,17,color=MUTED,width=855,x=52)
        c.setFillColor(HexColor('#1C392F'));c.rect(0,0,w,109,fill=1,stroke=0)
        para(c,82,escape(caption),17.1,21.2,color=WHITE,width=850,x=52)
        label(c,52,19,'Backus, Blake, Larsen & Tadelis   /   eBay Best Offer Sequential Bargaining',9.3,color=MUTED)
        label(c,908,19,f'{i+1} / {len(story)}',9.3,color=MUTED,align='right')
        c.showPage()
    c.save()
    with pdfium.PdfDocument(pdf) as doc:
        for i,page in enumerate(doc):
            page.render(scale=4/3).to_pil().convert('RGB').save(folder/f'scene{i}.png')


def run(command):
    subprocess.run(command,check=True,stdout=subprocess.DEVNULL)


def clip(d,out,narrate):
    ffmpeg=shutil.which('ffmpeg')
    if not ffmpeg:
        raise ValueError('Install ffmpeg with the libx264 encoder.')
    voice=shutil.which('espeak-ng') or shutil.which('espeak')
    if narrate and not voice:
        raise ValueError('Install espeak-ng for --narrate, or omit it for the fully captioned cut.')
    story=slides(d)
    if d['diag']:
        largest=max(d['diag'],key=lambda m:d['diag'][m]['arms']['none']['invalid'])
        n=d['diag'][largest]['arms']['none']
        if n['invalid']:
            length=n['invalid_finish_reasons'].get('length',0)
            details=[('Model',NAMES[largest]),('Without history',f"{n['invalid']} invalid replies out of {n['n']}."),
                     ('Provider finish reason',f"{length} invalid returns reported a length limit.")]
            story.insert(-1,('Check the output','A wrong score can start with an unfinished reply.',details,
                             'Strict scores count invalid outputs as wrong. The report also compares the same offers when both model outputs were valid.'))
    with TemporaryDirectory() as td:
        temp=Path(td)
        graphics(temp,d,story)
        fragments=[]
        for i,(_,title,details,caption) in enumerate(story):
            image=temp/f'scene{i}.png'
            mp4=temp/f'clip{i}.mp4'
            duration=[8,10,11,11,10,10,9][i]
            cmd=[ffmpeg,'-hide_banner','-loglevel','error','-y','-loop','1','-framerate','12','-i',str(image)]
            if narrate:
                wav=temp/f'voice{i}.wav'
                spoken=title+' '+(' '.join(f'{k}. {v}.' for k,v in details) if i==4 else '')+' '+caption
                run([voice,'-v','en-us','-s','155','-w',str(wav),spoken])
                import wave
                with wave.open(str(wav)) as sound:
                    duration=max(duration,sound.getnframes()/sound.getframerate()+.7)
                cmd+=['-i',str(wav),'-af','adelay=250|250,apad','-c:a','aac','-ar','44100','-b:a','96k']
            cmd+=['-t',f'{duration:.3f}','-c:v','libx264','-preset','veryfast','-crf','22','-pix_fmt','yuv420p',
                  '-vf','fade=t=in:st=0:d=0.28',str(mp4)]
            run(cmd)
            fragments.append(mp4)
        concat=temp/'scenes.txt'
        concat.write_text(''.join(f"file '{p.name}'\n" for p in fragments))
        out.parent.mkdir(parents=True,exist_ok=True)
        built=temp/'demo.mp4'
        run([ffmpeg,'-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(concat),
             '-c','copy','-movflags','+faststart',str(built)])
        shutil.copyfile(built,out)
    print(f'{out}: {len(story)} scenes, {out.stat().st_size:,} bytes, '+('narrated and captioned' if narrate else 'captioned'))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--scored-dir',type=Path,help='Published four-model or expanded readout with source_proof.json. Defaults to the scored 99-offer Astra pilot.')
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--narrate',action='store_true',help='Add offline English narration using installed espeak-ng.')
    args=ap.parse_args()
    clip(load_data(args.scored_dir),args.output,args.narrate)
