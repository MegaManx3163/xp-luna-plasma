// Renders the XP "Welcome" background used as the lock screen wallpaper
import QtQuick
Rectangle {
    id: root
    color: "#5A7EDC"
    readonly property real s: Math.max(1, height / 768)
    Rectangle {
        id: top
        anchors { left: parent.left; right: parent.right; top: parent.top }
        height: Math.round(78 * root.s)
        color: "#00309C"
    }
    Image {
        anchors { left: parent.left; right: parent.right; top: top.bottom }
        height: 2
        source: "images/topline.png"
        fillMode: Image.Stretch
    }
    Image {
        anchors { left: parent.left; top: top.bottom; topMargin: 2 }
        source: "images/glow.png"
        width: 219 * root.s
        height: 207 * root.s
        smooth: true
    }
    Rectangle {
        id: bottom
        anchors { left: parent.left; right: parent.right; bottom: parent.bottom }
        height: Math.round(94 * root.s)
        color: "#003399"
    }
    Image {
        anchors { left: parent.left; right: parent.right; bottom: bottom.top }
        height: 3
        source: "images/bottomline.png"
        fillMode: Image.Stretch
    }
    Image {
        source: "images/xplogo.png"
        width: 137 * root.s * 1.4
        height: 86 * root.s * 1.4
        smooth: true
        anchors {
            horizontalCenter: parent.horizontalCenter
            horizontalCenterOffset: -parent.width * 0.3
            verticalCenter: parent.verticalCenter
        }
    }
}
