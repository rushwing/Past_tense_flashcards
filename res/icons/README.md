# App Icons

This folder contains the application icon for VerbMaster.

## Files

- **VerbMaster.icns** - macOS app icon (used by Nuitka build)
- **apple-touch-icon-*.png** - Source PNG icons in various sizes
- **favicon.ico** - Web favicon

## How the Icon Was Created

```bash
# 1. Create iconset directory
mkdir VerbMaster.iconset

# 2. Generate all required sizes from source PNG
sips -z 16 16 apple-touch-icon-180x180.png --out VerbMaster.iconset/icon_16x16.png
sips -z 32 32 apple-touch-icon-180x180.png --out VerbMaster.iconset/icon_16x16@2x.png
# ... (all sizes from 16x16 to 512x512@2x)

# 3. Convert to .icns format
iconutil -c icns VerbMaster.iconset -o VerbMaster.icns

# 4. Cleanup
rm -rf VerbMaster.iconset
```

## Icon Sizes Required for macOS

| Size | Filename | Usage |
|------|----------|-------|
| 16x16 | icon_16x16.png | Small icon |
| 32x32 | icon_16x16@2x.png | Small icon @2x |
| 32x32 | icon_32x32.png | Medium icon |
| 64x64 | icon_32x32@2x.png | Medium icon @2x |
| 128x128 | icon_128x128.png | Large icon |
| 256x256 | icon_128x128@2x.png | Large icon @2x |
| 256x256 | icon_256x256.png | Very large icon |
| 512x512 | icon_256x256@2x.png | Very large icon @2x |
| 512x512 | icon_512x512.png | Retina icon |
| 1024x1024 | icon_512x512@2x.png | Retina icon @2x |

## Updating the Icon

To change the app icon:

1. **Replace source PNG**: Add new icon as `apple-touch-icon-180x180.png` (or use another size)
2. **Regenerate .icns**: Run the commands above to create new `VerbMaster.icns`
3. **Rebuild app**: Run `python scripts/build.py --clean`

## Icon Integration

The icon is integrated into the build process in `scripts/backend_build.py`:

```python
icon_file = project_root / "res" / "icons" / "VerbMaster.icns"

nuitka_cmd = (
    "... "
    "--macos-create-app-bundle "
    f"--macos-app-icon={icon_file} "
    "--macos-app-name=VerbMaster "
    "..."
)
```

This creates a `.app` bundle with:
- Custom icon visible in Finder
- Proper macOS application structure
- Icon in Dock when running

## Tools Used

- **iconutil** - macOS built-in tool to create .icns files
- **sips** - macOS scriptable image processing system
- Both come pre-installed on macOS

## Resources

- [Apple Human Interface Guidelines - App Icons](https://developer.apple.com/design/human-interface-guidelines/app-icons)
- [iconutil man page](https://ss64.com/osx/iconutil.html)
