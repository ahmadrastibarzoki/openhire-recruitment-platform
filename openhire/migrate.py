"""Import synthetic applications from a previous store; never overwrite existing records."""
import argparse
from .storage import ExcelRepository, SqlRepository


def migrate(source, target):
    existing = {a.id for a in target.list()}
    inserted=skipped=0
    for item in source.list():
        if item.id in existing:
            skipped+=1
            continue
        target.add(item)
        existing.add(item.id)
        inserted+=1
    return {"inserted":inserted,"skipped":skipped}


def main():
    import os
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--excel")
    group.add_argument("--source-url-env",help="Environment variable containing source SQL URL")
    args=parser.parse_args()
    target_url=os.environ.get("OPENHIRE_DATABASE_URL")
    if not target_url:
        parser.error("Set OPENHIRE_DATABASE_URL explicitly")
    source=ExcelRepository(args.excel) if args.excel else SqlRepository(os.environ[args.source_url_env])
    print(migrate(source,SqlRepository(target_url)))

if __name__=="__main__":
    main()
