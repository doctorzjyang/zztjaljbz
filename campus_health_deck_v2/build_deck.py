import json, shutil, zipfile, math
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageFont
from pptx import Presentation
from pptx.util import Inches

ROOT=Path(__file__).resolve().parent
def build():
    pages=json.loads((ROOT/'content_delivery.json').read_text(encoding='utf-8'))
    manifest=json.loads((ROOT/'manifest.json').read_text(encoding='utf-8'))
    sources=json.loads((ROOT/'sources_delivery.json').read_text(encoding='utf-8'))
    assert len(pages)==len(manifest)==38
    (ROOT/'images').mkdir(exist_ok=True)
    prs=Presentation(); prs.slide_width=Inches(16); prs.slide_height=Inches(9)
    notes=['# 修订版逐页讲述提示\n']
    for i,(p,src) in enumerate(zip(pages,manifest),1):
        dest=ROOT/'images'/f'slide_{i:02d}.png'
        shutil.copy2(src,dest)
        im=Image.open(dest).convert('RGB')
        fitted=ImageOps.pad(im,(1920,1080),method=Image.Resampling.LANCZOS,color='#F7F4EC')
        display=ROOT/'images'/f'slide_{i:02d}_display.jpg'; fitted.save(display,quality=96,subsampling=0)
        slide=prs.slides.add_slide(prs.slide_layouts[6])
        pic=slide.shapes.add_picture(str(display),0,0,width=prs.slide_width,height=prs.slide_height)
        pic.name=p['title']
        talk=p['title']+'\n\n'+'\n'.join(p['lines'])+'\n\n重点：'+p['takeaway']
        for key in ('source','extraSource','thirdSource'):
            if p.get(key):
                s=sources[p[key]]; talk+='\n\n'+s['label']+'\n'+s['url']
        if i==19: talk+='\n\n讲述补充：48/72小时是校园防控管理间隔，不是排毒终止点。流感的48小时从不用退热药且体温正常、相关症状消失后算起。诺如72小时从呕吐、腹泻等症状完全消失后算起，期间再出现症状需重新评估。儿童排毒可能更久，返校仍要手卫生。各地规定存在差异，学校确认最新属地要求。'
        if i==20: talk+='\n\n讲述补充：手足口康复后一周并不等于从起病算一周。水痘核心条件为全部干燥结痂，不用等痂皮掉光；属地最低天数需同时满足。非典型无疱疹病例由医生与校医判断。未核实为上海统一规则的14天不写成绝对标准。'
        if i==30: talk+='\n\n讲述补充：同一教室不等于暴露剂量完全一样，没症状也不等于未感染。正气为中医理论概念，不能等同白细胞或免疫球蛋白等单个指标。必要时调护须先评估生长发育、疫苗、基础疾病和感染史，不承诺不再感染。'
        slide.notes_slide.notes_text_frame.text=talk
        notes.extend([f'## {i}. {p["title"]}\n',talk+'\n'])
    prs.core_properties.title='冬季校园传染病：家长不慌，学校不乱（修订版）'
    prs.core_properties.author='杨周剑'
    prs.core_properties.subject='上海中医药大学附属曙光医院 中医儿科 主任医师'
    out=ROOT/'冬季校园传染病_杨周剑_无页码修订版.pptx'; prs.save(out)
    (ROOT/'逐页讲述提示.md').write_text('\n'.join(notes),encoding='utf-8')
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',20)
    for batch in range(math.ceil(len(pages)/12)):
        sheet=Image.new('RGB',(1600,790),'#e6e8e6'); d=ImageDraw.Draw(sheet)
        for k in range(12):
            n=batch*12+k+1
            if n>len(pages): break
            im=Image.open(ROOT/'images'/f'slide_{n:02d}_display.jpg'); im.thumbnail((390,220))
            x=k%4*400+5; y=k//4*263+5; sheet.paste(im,(x,y)); d.text((x,y+222),f'{n:02d}',font=font,fill='#17354A')
        sheet.save(ROOT/f'preview_{batch+1}.jpg',quality=95)
    check=Presentation(out)
    assert len(check.slides)==38
    assert all(len(s.shapes)==1 and s.shapes[0].shape_type==13 for s in check.slides)
    with zipfile.ZipFile(out) as z: assert z.testzip() is None
    print('Validated 38 slides, one picture per slide; PPTX integrity passed.')
    print(out)
if __name__=='__main__': build()
