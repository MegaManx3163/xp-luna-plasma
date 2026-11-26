// Windows XP "Welcome" splash for Plasma 6 (drawn after login while the desktop loads)
import QtQuick

Rectangle {
    id: root
    color: "#5A7EDC"
    property int stage
    readonly property real s: Math.max(1, height / 768)
    // English or Brazilian Portuguese, following the system language
    readonly property bool pt: {
        const l = (Qt.uiLanguages && Qt.uiLanguages.length) ? Qt.uiLanguages[0] : Qt.locale().name
        return l.toLowerCase().startsWith("pt")
    }


    Rectangle {                       // top band
        id: top
        anchors { left: parent.left; right: parent.right; top: parent.top }
        height: Math.round(78 * root.s)
        color: "#00309C"
    }
    Image { anchors { left: parent.left; right: parent.right; top: top.bottom }
            height: 2; source: "images/topline.png"; fillMode: Image.Stretch }
    Image { anchors { left: parent.left; top: top.bottom; topMargin: 2 }
            source: "images/glow.png"; width: 219 * root.s; height: 207 * root.s; smooth: true }

    Rectangle {                       // bottom band
        id: bottom
        anchors { left: parent.left; right: parent.right; bottom: parent.bottom }
        height: Math.round(94 * root.s)
        color: "#003399"
    }
    Image { anchors { left: parent.left; right: parent.right; bottom: bottom.top }
            height: 3; source: "images/bottomline.png"; fillMode: Image.Stretch }

    Image {                           // centre divider
        id: divider
        x: Math.round(parent.width / 2)
        anchors.verticalCenter: parent.verticalCenter
        width: 1; height: 340 * root.s; source: "images/divider.png"; fillMode: Image.Stretch
    }

    Item {
        id: content
        anchors.fill: parent
        opacity: 0
        Text {
            text: root.pt ? "bem-vindo" : "welcome"
            color: "#FFFFFF"
            font { family: "Franklin Gothic Medium"; italic: true; pixelSize: Math.round(48 * root.s) }
            anchors { right: parent.horizontalCenter; rightMargin: Math.round(28 * root.s); verticalCenter: parent.verticalCenter }
            style: Text.Raised; styleColor: "#3A5AB8"
        }
        NumberAnimation on opacity { id: fadeIn; from: 0; to: 1; duration: 600; running: true }
    }
}
