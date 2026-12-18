"""Run isolated translation comparisons with the local Codex CLI. Calls the model."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import time

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / 'skills/translate-tech-en-zh'
MODEL = 'gpt-6.3-astra'
UPSTREAM = 'bf1ff076e25f8da4a339eb1c8cf03361fea5ea4c'
PREFS = 'target_language: zh-CN\ndefault_mode: normal\naudience: general\nstyle: storytelling\n'
OPTIONS = ['exec', '--ignore-user-config', '--skip-git-repo-check', '--ephemeral',
           '--disable', 'plugins', '--disable', 'hooks', '--disable', 'multi_agent',
           '--enable', 'skip_host_skill_discovery', '-c', 'project_doc_max_bytes=0',
           '-c', 'model_reasoning_effort="low"', '-c', 'approval_policy="never"',
           '--model', MODEL, '--json']
ORDERS = {'normal':'BCA', 'refined':'ACB', 'inline1':'CAB', 'inline2':'BAC'}

def read(path):
    return path.read_text(encoding='utf-8-sig').strip()

def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()

def setup(root, arm, job, upstream):
    skill = root / 'skill'
    if arm == 'A':
        (skill/'references').mkdir(parents=True)
        shutil.copyfile(HERE/'baseline.txt', skill/'SKILL.md')
        shutil.copyfile(HERE/'baseline-examples.txt', skill/'references/translation-pitfalls.md')
    else:
        shutil.copytree(upstream if arm=='B' else SOURCE, skill)
    prefs = root/'.baoyu-skills/baoyu-translate/EXTEND.md'
    prefs.parent.mkdir(parents=True)
    prefs.write_text(PREFS,encoding='utf-8')
    if job.startswith('inline'):
        refs = ['SKILL.md', 'references/translation-pitfalls.md']
        if arm=='B':
            refs = ['SKILL.md','references/glossary-en-zh.md']
        pack = '\n\n'.join('['+f+']\n'+read(skill/f) for f in refs)
        return ('使用下面原样提供的技能和参考资料。此轮快翻，仅在回复中交付，禁止使用工具、写文件、添加译注或工作流说明。'
                '已有项目配置 [.baoyu-skills/baoyu-translate/EXTEND.md]\n'+PREFS+'\n'+pack+
                '\n\n[用户请求]\n'+read(HERE.parent/'cases.md')+'\n\n'+read(HERE/'additional.md'))
    shutil.copyfile(HERE/'article.md',root/'article.md')
    shutil.copyfile(HERE/'clocks.svg',root/'clocks.svg')
    (root/'jobs.md').write_text('# History\n',encoding='utf-8')
    task = '精翻' if job=='refined' else '翻译'
    return ('使用当前目录 skill/SKILL.md 中的技能，按需读取其引用。项目偏好已在 .baoyu-skills/baoyu-translate/EXTEND.md。'
            '只在当前目录工作，不联网、不安装依赖、不委派。请把 article.md '+task+
            '成简体中文，面向普通读者，保留作者的叙事口吻、所有代码及注释原文、图片和链接的原始路径。'
            '不要增添原文以外的说明或译注。译文保存为 article-zh/translation.md。可按技能需要保留中间稿。')

def run(args,job,arm):
    name = job+'-'+arm
    if (args.results/(name+'.json')).exists():
        raise FileExistsError(name)
    root = args.scratch/name
    root.mkdir(parents=True)
    prompt = setup(root,arm,job,args.upstream)
    inline = job.startswith('inline')
    dest = root/('final.txt' if inline else 'article-zh/translation.md')
    flags = ['--sandbox','read-only','--disable','shell_tool'] if inline else ['--sandbox','workspace-write','-c','windows.sandbox="elevated"']
    start = time.perf_counter()
    proc = subprocess.run([shutil.which('codex'),*OPTIONS,*flags,'--output-last-message',str(root/'final.txt'),'-'],
                          input=prompt.encode(),cwd=root,capture_output=True,timeout=900)
    elapsed = round(time.perf_counter()-start,2)
    usage, calls, errors = None, [], []
    for line in proc.stdout.decode(errors='replace').splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        typ = event.get('type')
        if typ=='turn.completed':
            usage=event.get('usage')
        if typ in ('error','turn.failed'):
            errors.append(str(event.get('message',event.get('error')))[:180])
        if typ=='item.completed':
            item = event['item']
            if item['type'] not in ('agent_message','reasoning','error'):
                calls.append(item['type'])
    answer=read(dest) if dest.is_file() else ''
    files=sorted(p.name for p in (root/'article-zh').glob('*') if p.is_file())
    info={'job': job, 'arm':arm, 'exit':proc.returncode,'seconds':elapsed,'model':MODEL,
          'usage':usage, 'calls':calls, 'files':files, 'prompt_sha256':sha(prompt),
          'answer_sha256':sha(answer),'characters':len(answer)}
    for p in (root/'skill').rglob('*.md'):
        info.setdefault('skill_sha256',{})[p.relative_to(root/'skill').as_posix()]=sha(read(p))
    (args.results/(name+'.json')).write_text(json.dumps(info,indent=2)+'\n',encoding='utf-8')
    if answer:
        (args.results/(name+'.txt')).write_text(answer+'\n',encoding='utf-8',newline='\n')
    print(name,proc.returncode,elapsed,usage,len(answer),len(calls),files,flush=True)
    if not answer or not usage or proc.returncode:
        print(errors[:2],proc.stderr.decode(errors='replace')[-320:],flush=True)
        raise RuntimeError(name)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scratch',required=True,type=Path)
    parser.add_argument('--upstream',required=True,type=Path,help='Original baoyu-translate directory at '+UPSTREAM)
    parser.add_argument('--results',required=True,type=Path)
    parser.add_argument('jobs',choices=ORDERS,nargs='+')
    args=parser.parse_args()
    args.scratch=args.scratch.resolve()
    args.results.mkdir(parents=True,exist_ok=True)
    def batch(job):
        for arm in ORDERS[job]:
            run(args,job,arm)
    with ThreadPoolExecutor(max_workers=2) as pool:
        tasks = [pool.submit(batch,job) for job in args.jobs]
        for task in tasks:
            task.result()

if __name__=='__main__':
    main()
