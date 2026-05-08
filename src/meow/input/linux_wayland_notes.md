# Linux Wayland Text Injection Notes

## Security Model

Wayland prevents cross-application input injection by design. Unlike X11, there is no equivalent to `SendEvent` for synthetic key events. This is an intentional security feature.

## Available Workarounds

### ydotool
- Uses Linux uinput kernel interface
- Works on any display server (X11, Wayland, TTY)
- **Limitation**: ASCII characters only (no Unicode)
- Requires root or uinput group membership

### wtype
- Wayland-native, uses `virtual-keyboard-unstable-v2` protocol
- **Limitation**: Not supported by all compositors
- GNOME/Mutter support is incomplete

### dotool
- Similar to ydotool but more modern
- Still limited by uinput constraints

## Compositor Behavior

| Compositor | ydotool | wtype | Notes |
|-----------|---------|-------|-------|
| GNOME/Mutter | Partial | No | Strict security model |
| KDE/KWin | Yes | Partial | More permissive |
| Sway | Yes | Yes | Full support |

## Recommendation

Use **X11** for now. Wayland support is a known limitation documented here.

## Relevant Links

- [ydotool GitHub](https://github.com/ReimuNotMoe/ydotool)
- [wtype GitHub](https://github.com/atx/wtype)
- [GNOME Wayland input injection issue](https://gitlab.gnome.org/GNOME/mutter/-/issues/1320)
