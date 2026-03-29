#!/usr/bin/env python3

import qrcode
from PIL import Image, ImageDraw
import sys
import threading
import time

def loading_animation(stop_event, message="Generating..."):
    chars = "|/-\\"
    idx = 0
    while not stop_event.is_set():
        sys.stdout.write(f"\r\033[96m{message} {chars[idx % len(chars)]}\033[0m")
        sys.stdout.flush()
        idx += 1
        time.sleep(0.1)
    sys.stdout.write(f"\r\033[96m{message} Done!\033[0m\n")
    sys.stdout.flush()

def generate_infinite_qr(data, filename="infinite_qr.gif", frames=60, size=1024):
    # Increased version to 5 for a denser grid
    qr = qrcode.QRCode(
        version=5,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    base_img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    
    # Balanced zoom_range to prevent data destruction
    zoom_range = 3.0 
    
    # Cut a clean white hole in the center so the next layer doesn't abruptly slice data blocks.
    # The hole must be slightly larger than the inner scale to prevent antialiasing artifacts (faint lines).
    draw_base = ImageDraw.Draw(base_img)
    bw, bh = base_img.size
    hole_w = bw / zoom_range
    hole_h = bh / zoom_range
    margin = 2 # slightly larger than 1 source pixel to capture bilinear blur
    draw_base.rectangle(
        [
            (bw - hole_w)/2 - margin,
            (bh - hole_h)/2 - margin,
            (bw + hole_w)/2 + margin,
            (bh + hole_h)/2 + margin
        ],
        fill="white"
    )

    img_list = []

    for i in range(frames):
        current_scale = pow(zoom_range, i / frames)
        frame = Image.new("RGB", (size, size), "white")
        
        # Layer 1: Outer QR
        outer_dim = int(size * current_scale)
        outer_qr = base_img.resize((outer_dim, outer_dim), Image.BILINEAR)
        outer_pos = (size - outer_dim) // 2
        frame.paste(outer_qr, (outer_pos, outer_pos))
        
        # Layer 2: Inner QR
        inner_dim = int(outer_dim / zoom_range)
        inner_qr = base_img.resize((inner_dim, inner_dim), Image.BILINEAR)
        inner_pos = (size - inner_dim) // 2
        frame.paste(inner_qr, (inner_pos, inner_pos))
        
        # Layer 3: Deep QR
        deep_dim = int(inner_dim / zoom_range)
        deep_qr = base_img.resize((deep_dim, deep_dim), Image.BILINEAR)
        deep_pos = (size - deep_dim) // 2
        frame.paste(deep_qr, (deep_pos, deep_pos))

        # Layer 4: Deeper QR
        deeper_dim = int(deep_dim / zoom_range)
        deeper_qr = base_img.resize((deeper_dim, deeper_dim), Image.BILINEAR)
        deeper_pos = (size - deeper_dim) // 2
        frame.paste(deeper_qr, (deeper_pos, deeper_pos))

        # Layer 5: Deepest QR (appears earlier as a small dot)
        deepest_dim = int(deeper_dim / zoom_range)
        if deepest_dim > 0:
            deepest_qr = base_img.resize((deepest_dim, deepest_dim), Image.BILINEAR)
            deepest_pos = (size - deepest_dim) // 2
            frame.paste(deepest_qr, (deepest_pos, deepest_pos))

        # Layer 6: Even Deepest QR (truly seamless dot)
        even_deepest_dim = int(deepest_dim / zoom_range)
        if even_deepest_dim > 0:
            even_deepest_qr = base_img.resize((even_deepest_dim, even_deepest_dim), Image.BILINEAR)
            even_deepest_pos = (size - even_deepest_dim) // 2
            frame.paste(even_deepest_qr, (even_deepest_pos, even_deepest_pos))

        img_list.append(frame.convert("RGB"))

    img_list[0].save(
        filename,
        save_all=True,
        append_images=img_list[1:],
        duration=24, # ~30fps
        loop=0,
        optimize=True
    )

if __name__ == "__main__":
    # ANSI Color Codes
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

    print(f"\n{CYAN}{BOLD}Infinite QR Code Generator{RESET}\n")
    
    data = input(f"{YELLOW}>{RESET} Enter QR Content (URL or Text): ").strip()
    while not data:
        print(f"{RED}  Content cannot be empty. Please try again.{RESET}")
        data = input(f"{YELLOW}>{RESET} Enter QR Content (URL or Text): ").strip()
        
    filename = input(f"{YELLOW}>{RESET} Enter Output Filename [default: infinite_qr.gif]: ").strip()
    if not filename:
        filename = "infinite_qr.gif"
        
    if not filename.lower().endswith(".gif"):
        filename += ".gif"
        
    # print(f"\n\033[96mGenerating '{filename}' with content '{data}'...\033[0m")
    print()
    
    stop_event = threading.Event()
    anim_thread = threading.Thread(target=loading_animation, args=(stop_event, f"Generating '{filename}'..."))
    anim_thread.start()
    
    try:
        generate_infinite_qr(data, filename)
        stop_event.set()
        anim_thread.join()
        print(f"\033[92m\033[1mSuccess! Infinite QR Code saved to {filename}\033[0m\n")
    except Exception as e:
        stop_event.set()
        anim_thread.join()
        print(f"\033[91m\033[1mError generating QR code: {e}\033[0m\n")

