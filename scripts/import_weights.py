"""Copy authorized course checkpoints from an existing local clone."""
import argparse
import shutil
from pathlib import Path

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("course_repo",type=Path,help="Local ai-nst-project directory")
    parser.add_argument("--destination",type=Path,default=Path(__file__).resolve().parent.parent/"weights")
    parser.add_argument("--overwrite",action="store_true")
    args=parser.parse_args()
    sources={
        "vgg_normalised.pth":args.course_repo/"NST_Code"/"vgg_normalised.pth",
        "decoder_final.pth":args.course_repo/"NST_Code"/"experiment"/"final_exp"/"decoder_final.pth",
    }
    for name,source in sources.items():
        if not source.is_file():
            parser.error(f"Missing {name}; check course repo location.")
        if (args.destination/name).exists() and not args.overwrite:
            parser.error(f"{name} already exists. Use --overwrite only to replace it.")
    args.destination.mkdir(parents=True,exist_ok=True)
    for name,source in sources.items():
        shutil.copy2(source,args.destination/name)
        print(f"Copied {name} ({source.stat().st_size:,} bytes)")
    print("Local files only. Verify checkpoint sources and permission; do not commit them.")

if __name__=="__main__":main()
