"""Train an AdaIN decoder from a trusted frozen normalized VGG encoder.

Run from the repository root with python -m scripts.train_decoder --help.
Use only images that you have permission to train on.
"""
import argparse
import json
import random
from pathlib import Path
from datetime import datetime, timezone

def image_files(root):
    return sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in {".jpg",".jpeg",".png",".webp"})

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--content-dir",type=Path,required=True)
    parser.add_argument("--style-dir",type=Path,required=True)
    parser.add_argument("--encoder",type=Path,default=Path("weights/vgg_normalised.pth"))
    parser.add_argument("--output",type=Path,default=Path("runs/decoder_trained.pth"))
    parser.add_argument("--resume-decoder",type=Path)
    parser.add_argument("--size",type=int,default=256)
    parser.add_argument("--batch-size",type=int,default=2)
    parser.add_argument("--steps",type=int,default=100)
    parser.add_argument("--lr",type=float,default=1e-4)
    parser.add_argument("--style-weight",type=float,default=10)
    parser.add_argument("--seed",type=int,default=42)
    args=parser.parse_args()
    if args.size not in {64,128,192,256,384,512} or not 1<=args.batch_size<=16 or args.steps<1 or args.lr<=0 or args.style_weight<0:
        parser.error("Invalid size, batch size, steps, learning rate or style weight.")
    contents=image_files(args.content_dir);styles=image_files(args.style_dir)
    if not contents or not styles:
        parser.error("Both image directories must contain supported files.")
    import numpy as np
    import torch
    from torch.nn.functional import mse_loss
    from PIL import Image, ImageOps
    from styleforge.models import load_encoder, load_decoder, Decoder
    from styleforge.adain import adaptive_normalize, channel_stats
    from styleforge.engine import choose_device
    rng=random.Random(args.seed)
    torch.manual_seed(args.seed)
    device=choose_device(torch)
    encoder=load_encoder(args.encoder).to(device).eval()
    decoder=(load_decoder(args.resume_decoder) if args.resume_decoder else Decoder()).to(device).train()
    optimizer=torch.optim.Adam(decoder.parameters(),lr=args.lr)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    history=[]
    def batch(files):
        images=[]
        for _ in range(args.batch_size):
            with Image.open(rng.choice(files)) as im:
                rgb=ImageOps.fit(ImageOps.exif_transpose(im).convert("RGB"),(args.size,args.size))
                image=torch.from_numpy(np.asarray(rgb,dtype=np.float32)/255).permute(2,0,1)
                images.append(image)
        return torch.stack(images).to(device)
    print(f"Training decoder on {device}. Encoder parameters are frozen.")
    for step in range(1,args.steps+1):
        content,style=batch(contents),batch(styles)
        with torch.no_grad():
            content_features=encoder(content)
            style_features=encoder(style)
            target=adaptive_normalize(content_features[-1],style_features[-1])
        reconstructed=decoder(target)
        output_features=encoder(reconstructed)
        loss_c=mse_loss(output_features[-1],target)
        loss_s=0
        for generated,reference in zip(output_features,style_features):
            gm,gs=channel_stats(generated);rm,rs=channel_stats(reference)
            loss_s=loss_s+mse_loss(gm,rm)+mse_loss(gs,rs)
        total=loss_c+args.style_weight*loss_s
        optimizer.zero_grad(set_to_none=True)
        total.backward()
        optimizer.step()
        record={"step":step,"content_loss":float(loss_c.detach().cpu()),"style_loss":float(loss_s.detach().cpu()),"total":float(total.detach().cpu())}
        history.append(record)
        if step==1 or step%10==0 or step==args.steps:
            print(json.dumps(record))
    torch.save(decoder.cpu().state_dict(),args.output)
    meta={"created":datetime.now(timezone.utc).isoformat(),"device":str(device),"configuration":vars(args),"losses":history}
    args.output.with_suffix(".json").write_text(json.dumps(meta,default=str,indent=2))
    print(f"Saved {args.output}. Validate on held-out content/style pairs before using it.")

if __name__=="__main__":main()
