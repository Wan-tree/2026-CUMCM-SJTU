"""Keep the standalone Q4 client byte-identical to the maintained Q3 client."""
import argparse
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true', help='check without writing')
    mode.add_argument('--write', action='store_true', help='copy Q3 client to Q4')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1] / 'B题'
    source = root / '第三问程序/q3_client.py'
    target = root / '第四问程序/q4_client.py'
    content = source.read_bytes()
    if args.write and target.read_bytes() != content:
        target.write_bytes(content)
    if target.read_bytes() != content:
        parser.exit(1, 'Client copies differ; review Q3, then run --write.\n')
    print('Q3/Q4 client copies are byte-identical; standalone imports unchanged.')


if __name__ == '__main__':
    main()
