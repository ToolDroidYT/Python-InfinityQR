import qrcode
from PIL import Image, ImageDraw

def generate_infinite_qr(data, filename="infinite_qr.gif", frames=60, size=800):
    # Increased version to 5 for a denser grid
    qr = qrcode.QRCode(
        version=5,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    base_img = qr.make_image(fill_color="black", back_color="white").convert("RGBA")
    
    # Balanced zoom_range to prevent data destruction
    zoom_range = 3.0 
    
    img_list = []

    for i in range(frames):
        current_scale = pow(zoom_range, i / frames)
        frame = Image.new("RGBA", (size, size), "white")
        
        # Layer 1: Outer QR
        outer_dim = int(size * current_scale)
        outer_qr = base_img.resize((outer_dim, outer_dim), Image.NEAREST)
        
        mask = Image.new("L", (outer_dim, outer_dim), 255)
        draw = ImageDraw.Draw(mask)
        
        hole_size = int(outer_dim / zoom_range)
        left = (outer_dim - hole_size) // 2
        top = (outer_dim - hole_size) // 2
        draw.rectangle([left, top, left + hole_size, top + hole_size], fill=0)
        
        outer_pos = (size - outer_dim) // 2
        frame.paste(outer_qr, (outer_pos, outer_pos), mask)
        
        # Layer 2: Inner QR
        inner_dim = int(outer_dim / zoom_range)
        inner_qr = base_img.resize((inner_dim, inner_dim), Image.NEAREST)
        inner_pos = (size - inner_dim) // 2
        frame.paste(inner_qr, (inner_pos, inner_pos))
        
        # Layer 3: Deep QR
        deep_dim = int(inner_dim / zoom_range)
        deep_qr = base_img.resize((deep_dim, deep_dim), Image.NEAREST)
        deep_pos = (size - deep_dim) // 2
        frame.paste(deep_qr, (deep_pos, deep_pos))

        # Layer 4: Deeper QR
        deeper_dim = int(deep_dim / zoom_range)
        deeper_qr = base_img.resize((deeper_dim, deeper_dim), Image.NEAREST)
        deeper_pos = (size - deeper_dim) // 2
        frame.paste(deeper_qr, (deeper_pos, deeper_pos))

        img_list.append(frame.convert("RGB"))

    img_list[0].save(
        filename,
        save_all=True,
        append_images=img_list[1:],
        duration=30,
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

    print(f"\n{CYAN}{BOLD}=== Infinite QR Code Generator ==={RESET}\n")
    
    data = input(f"{YELLOW}?{RESET} Enter QR Content (URL or Text): ").strip()
    while not data:
        print(f"{RED}  Content cannot be empty. Please try again.{RESET}")
        data = input(f"{YELLOW}?{RESET} Enter QR Content (URL or Text): ").strip()
        
    filename = input(f"{YELLOW}?{RESET} Enter Output Filename [default: infinite_qr.gif]: ").strip()
    if not filename:
        filename = "infinite_qr.gif"
        
    if not filename.lower().endswith(".gif"):
        filename += ".gif"
        
    print(f"\n{CYAN}Generating '{filename}' with content '{data}'...{RESET}")
    
    try:
        generate_infinite_qr(data, filename)
        print(f"{GREEN}{BOLD}Success! Infinite QR Code saved to {filename}{RESET}\n")
    except Exception as e:
        print(f"{RED}{BOLD}Error generating QR code: {e}{RESET}\n")

