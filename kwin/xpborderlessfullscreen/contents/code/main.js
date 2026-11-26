// Borderless-windowed games don't ask for fullscreen, so KWin keeps the always-visible
// taskbar above them. Promote game windows that cover their screen to real fullscreen.
//
// A window counts as a game when it has no server-side decoration, covers the screen
// (or the screen minus a taskbar-sized strip), and either:
//   * its window class matches GAMES below (Steam/Proton games are steam_app_<id>), or
//   * it has no .desktop entry (regular apps like Brave, VS Code, Discord all have one).
const GAMES = [/^steam_app_\d+/i, /zomboid/i];     // add more patterns here if a game is missed
const TASKBAR_SLACK = 48;

function covers(w) {
    const out = w.output ? w.output.geometry : workspace.clientArea(KWin.ScreenArea, w);
    const g = w.frameGeometry;
    return g.x <= out.x + 1 && g.y <= out.y + 1
        && g.x + g.width >= out.x + out.width - 1
        && g.y + g.height >= out.y + out.height - TASKBAR_SLACK;
}

function undecorated(w) {
    const f = w.frameGeometry, c = w.clientGeometry;
    return w.noBorder || (f.width === c.width && f.height === c.height);
}

function isGame(w) {
    // class/name only: titles are unreliable (an editor can have "Zomboid" in its title)
    const names = [w.resourceClass || "", w.resourceName || ""];
    if (GAMES.some(re => names.some(n => re.test(n)))) return true;
    return !w.desktopFileName;
}

function check(w) {
    if (!w || !w.normalWindow || w.fullScreen || !w.fullScreenable) return;
    if (undecorated(w) && covers(w) && isGame(w)) {
        w.fullScreen = true;
    }
}

function watch(w) {
    check(w);
    w.frameGeometryChanged.connect(() => check(w));
}

workspace.windowList().forEach(watch);
workspace.windowAdded.connect(watch);
