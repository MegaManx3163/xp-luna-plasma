// Windows XP: Win+M minimizes every window, Win+Shift+M brings them back.
let minimized = [];

function onThisDesktop(w) {
    return w.normalWindow && !w.skipTaskbar && w.minimizable
        && (w.onAllDesktops || w.desktops.indexOf(workspace.currentDesktop) >= 0);
}

registerShortcut("XP Minimize All", "XP: Minimize all windows (Win+M)", "Meta+M", function () {
    minimized = [];
    workspace.windowList().forEach(function (w) {
        if (onThisDesktop(w) && !w.minimized) {
            w.minimized = true;
            minimized.push(w);
        }
    });
});

registerShortcut("XP Undo Minimize All", "XP: Restore minimized windows (Win+Shift+M)", "Meta+Shift+M", function () {
    minimized.forEach(function (w) { if (w && w.minimized) w.minimized = false; });
    minimized = [];
});
