from bypass import CredentialBypass as cb

def main():
    methods = {
        '1': ('ExifTool Strip', cb.exif_strip),
        '2': ('Pixel Copy', cb.pixel_copy)
    }
    
    print("Content Credential Bypass Demo")
    img = input("Image path: ")
    
    for num, (name, _) in methods.items():
        print(f"{num}. {name}")
    
    choice = input("Method: ")
    if choice in methods:
        out = f"clean_{img}"
        if methods[choice][1](img, out):
            print(f"Success! Output: {out}")
            print("Verification:", cb.verify_clean(out))
        else:
            print("Failed")

if __name__ == "__main__":
    main()