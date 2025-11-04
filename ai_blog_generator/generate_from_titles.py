import json
import argparse
from generator import generate_from_list
from dotenv import load_dotenv
load_dotenv()

def load_input(file_path: str):
    with open(file_path, 'r', encoding='utf-8') as f:
    return json.load(f)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', required=True, help='Path to input JSON file with titles')
    parser.add_argument('--out', default='blog', help='Output directory')
    parser.add_argument('--hint', default='', help='Topic hint')
    args = parser.parse_args()


    data = load_input(args.input)
    generated_files = generate_from_list(data, args.out, args.hint)
    print("Generated:", generated_files)