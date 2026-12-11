"""Create Bedrock S3 data-source files with matching craft_id metadata. No AWS writes."""
import argparse
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]

def prepare(output):
    output.mkdir(parents=True, exist_ok=True)
    count=0
    for path in sorted((ROOT/'data/processed/documents').glob('*_docs.json')):
        if path.name == 'kalamkari_docs.json':
            continue
        for i,doc in enumerate(json.loads(path.read_text(encoding='utf-8'))['documents']):
            cid=doc['craft_id']
            if not re.fullmatch(r'[a-z0-9_]+',cid):
                raise ValueError('Invalid craft ID')
            folder=output/cid; folder.mkdir(exist_ok=True)
            file=folder/f'{i+1:04d}.txt'
            file.write_text(f"{doc['title']}\n\n{doc['content']}",encoding='utf-8')
            meta={'craft_id':cid,'craft_name':doc.get('metadata',{}).get('craft_name',cid),'document_id':doc['document_id'],'source_name':doc.get('source_name','')}
            if doc.get('source_url'):meta['source_url']=doc['source_url']
            Path(str(file)+'.metadata.json').write_text(json.dumps({'metadataAttributes':meta},ensure_ascii=False),encoding='utf-8')
            count+=1
    return count

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,default=ROOT/'bedrock_upload');args=parser.parse_args()
    print(f'Prepared {prepare(args.output)} documents and metadata sidecars in {args.output}')
