// Windows XP "Welcome" login screen for SDDM (Qt 6)
import QtQuick
import QtQuick.Controls

Rectangle {
    id: root
    color: "#5A7EDC"
    readonly property real s: Math.max(1, height / 768)
    property int current: (userModel && userModel.lastIndex >= 0) ? userModel.lastIndex : 0
    property string errorText: ""

    FontLoader { id: tahoma; source: "fonts/tahoma.ttf" }
    FontLoader { id: tahomaBd; source: "fonts/tahomabd.ttf" }
    FontLoader { id: franklin; source: "fonts/framd.ttf" }

    Connections {
        target: sddm
        function onLoginFailed() {
            root.errorText = "Did you forget your password? Please type your password again."
            pw.text = ""
            pw.forceActiveFocus()
        }
    }

    // ---- bands
    Rectangle { id: top; anchors { left: parent.left; right: parent.right; top: parent.top }
                height: Math.round(78 * root.s); color: "#00309C" }
    Image { anchors { left: parent.left; right: parent.right; top: top.bottom }
            height: 2; source: "images/topline.png"; fillMode: Image.Stretch }
    Image { anchors { left: parent.left; top: top.bottom; topMargin: 2 }
            source: "images/glow.png"; width: 219 * root.s; height: 207 * root.s; smooth: true }
    Rectangle { id: bottom; anchors { left: parent.left; right: parent.right; bottom: parent.bottom }
                height: Math.round(94 * root.s); color: "#003399" }
    Image { anchors { left: parent.left; right: parent.right; bottom: bottom.top }
            height: 3; source: "images/bottomline.png"; fillMode: Image.Stretch }
    Image { id: divider; x: Math.round(parent.width / 2); anchors.verticalCenter: parent.verticalCenter
            width: 1; height: 340 * root.s; source: "images/divider.png"; fillMode: Image.Stretch }

    // ---- left: logo + hint
    Image {
        id: logo
        source: "images/xplogo.png"
        width: 137 * root.s * 1.4; height: 86 * root.s * 1.4; smooth: true
        anchors { right: divider.left; rightMargin: 34 * root.s; bottom: parent.verticalCenter; bottomMargin: 4 * root.s }
    }
    Text {
        text: "To begin, click your user name"
        color: "white"
        font { family: tahoma.name; pixelSize: Math.round(14 * root.s) }
        anchors { right: logo.right; top: logo.bottom; topMargin: 14 * root.s }
    }

    // ---- right: users
    Column {
        id: users
        anchors { left: divider.right; leftMargin: 10 * root.s; verticalCenter: parent.verticalCenter }
        spacing: 6 * root.s
        Repeater {
            model: userModel
            delegate: Item {
                readonly property bool sel: index === root.current
                width: 308 * root.s * 1.2
                height: (sel ? 72 + 52 : 72) * root.s
                Image { visible: sel; source: "images/usersel.png"; anchors.fill: parent
                        fillMode: Image.Stretch; smooth: true; opacity: 1 }
                Image {
                    id: frame
                    x: 10 * root.s; y: 7 * root.s
                    width: 58 * root.s; height: 58 * root.s
                    source: sel ? "images/userframe-sel.png" : "images/userframe.png"
                    Image {
                        anchors.centerIn: parent; width: 48 * root.s; height: 48 * root.s
                        source: (model.icon && model.icon.toString().length) ? model.icon : "images/chess.png"
                        onStatusChanged: if (status === Image.Error) source = "images/chess.png"
                        fillMode: Image.PreserveAspectCrop; smooth: true
                    }
                }
                Text {
                    id: uname
                    text: model.realName || model.name
                    color: "white"
                    font { family: tahomaBd.name; bold: true; pixelSize: Math.round(19 * root.s) }
                    anchors { left: frame.right; leftMargin: 10 * root.s; top: frame.top; topMargin: 6 * root.s }
                }
                Column {
                    visible: sel
                    anchors { left: uname.left; top: uname.bottom; topMargin: 6 * root.s }
                    spacing: 4 * root.s
                    Text { text: "Type your password"; color: "white"; font { family: tahoma.name; pixelSize: Math.round(11 * root.s) } }
                    Row {
                        spacing: 6 * root.s
                        Rectangle {
                            width: 171 * root.s; height: 26 * root.s; radius: 4 * root.s; color: "white"
                            border.color: "#1A4FB0"
                            TextInput {
                                id: pwField
                                anchors { fill: parent; leftMargin: 6 * root.s; rightMargin: 6 * root.s }
                                verticalAlignment: TextInput.AlignVCenter
                                echoMode: TextInput.Password; passwordCharacter: "●"
                                font { family: tahoma.name; pixelSize: Math.round(13 * root.s) }
                                focus: sel
                                Component.onCompleted: if (sel) { root.pw = pwField; forceActiveFocus() }
                                onAccepted: root.login(model.name, text)
                            }
                        }
                        Image { id: go; source: goArea.containsMouse ? "images/go-hot.png" : "images/go.png"
                                width: 26 * root.s; height: 26 * root.s; smooth: true
                                MouseArea { id: goArea; anchors.fill: parent; hoverEnabled: true
                                            onClicked: root.login(model.name, pwField.text) } }
                    }
                }
                MouseArea {
                    anchors { left: parent.left; right: parent.right; top: parent.top }
                    height: 72 * root.s
                    enabled: !sel
                    onClicked: { root.current = index; root.errorText = "" }
                }
            }
        }
        Text {
            visible: root.errorText.length > 0
            text: root.errorText; color: "#FFE9A0"; wrapMode: Text.Wrap; width: 300 * root.s
            font { family: tahoma.name; pixelSize: Math.round(12 * root.s) }
        }
    }
    property Item pw: null

    function login(user, pass) {
        root.errorText = ""
        sddm.login(user, pass, sessionModel.lastIndex)
    }

    // ---- bottom band
    Row {
        anchors { left: parent.left; leftMargin: 24 * root.s; verticalCenter: bottom.verticalCenter }
        spacing: 8 * root.s
        Image { source: offArea.containsMouse ? "images/turnoff-hot.png" : "images/turnoff.png"
                width: 26 * root.s; height: 26 * root.s; smooth: true
                MouseArea { id: offArea; anchors.fill: parent; hoverEnabled: true; onClicked: sddm.powerOff() } }
        Text { text: "Turn off computer"; color: "white"; anchors.verticalCenter: parent.verticalCenter
               font { family: tahoma.name; pixelSize: Math.round(14 * root.s) }
               MouseArea { anchors.fill: parent; onClicked: sddm.powerOff() } }
    }
    Text {
        anchors { right: parent.right; rightMargin: 24 * root.s; verticalCenter: bottom.verticalCenter }
        horizontalAlignment: Text.AlignRight
        text: "After you log on, you can add or change accounts.\nJust go to System Settings and click Users."
        color: "white"; font { family: tahoma.name; pixelSize: Math.round(11 * root.s) }
    }
}
