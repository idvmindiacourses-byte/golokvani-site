import docx,re,sys,json
LAB={'te':('భావార్థం:','సారార్థవర్షిణీ:'),'en':('Translation:','Commentary:'),'hi':('भावार्थ:','सारार्थवर्षिणी:')}
def parse(path,lg):
    d=docx.Document(path); ps=[p for p in d.paragraphs]
    front=[];chapters=[];cur=None;v=None;mode=None
    tr,cm=LAB[lg]
    for p in ps:
        t=p.text.strip()
        if not t: continue
        bold=any(r.bold for r in p.runs if r.text.strip())
        if p.style.name.startswith('Heading'):
            cur={'title':t,'sub':'','verses':[]};chapters.append(cur);v=None;mode='chsub';continue
        if cur is None: front.append(t);continue
        if mode=='chsub' and not bold: cur['sub']=t;mode=None;continue
        if bold and re.fullmatch(r'\d+\.\d+(?:[–-]\d+)?',t):
            v={'id':t.replace('-','–'),'script':'','iast':'','meaning':'','sa':[],'comm':[],'other':[]};cur['verses'].append(v);mode='verse';continue
        if v is None: cur.setdefault('pre',[]).append(t);continue
        if bold and t.startswith(tr): v['meaning']=t[len(tr):].strip();mode='m';continue
        if bold and t.startswith('Sārārtha-varṣiṇī:'): v['sa'].append(t[len('Sārārtha-varṣiṇī:'):].strip());mode='sa';continue
        if bold and t.startswith(cm): v['comm'].append(t[len(cm):].strip());mode='c';continue
        if mode=='verse':
            if re.search(r'[a-zāīūṛṣṇśḥṁ]',t[:20]) and not re.search(r'[ऀ-౿]',t): v['iast']=t
            else: v['script']=t
            continue
        if mode=='sa': v['sa'].append(t);continue
        if mode=='c': v['comm'].append(t);continue
        if mode=='m': v['meaning']+='\n'+t;continue
        v['other'].append(t)
    return {'front':front,'chapters':chapters}
if __name__=='__main__':
    import glob
    out={}
    for lg,k in (('te','Telugu'),('en','English'),('hi','Hindi')):
        f=glob.glob(f'{sys.argv[1]}/*{k}.docx')[0]; out[lg]=parse(f,lg)
    json.dump(out,open(sys.argv[2],'w',encoding='utf-8'),ensure_ascii=False,indent=0)
