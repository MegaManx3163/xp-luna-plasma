// Windows XP "Turn off computer" dialog (bitmaps from msgina.dll), 313 x 198 like the original
import QtQuick

Item {
    id: c
    width: 313
    height: 198
    property string img: ""
    property var tr: ({ turnOffTitle: "Turn off computer", standBy: "Stand By", turnOffBtn: "Turn Off",
                        restart: "Restart", cancel: "Cancel" })
    signal standBy()
    signal turnOff()
    signal restart()
    signal cancel()

    Image { source: c.img + "turnoff-bg.png" }
    Text {
        x: 12; y: 9
        text: c.tr.turnOffTitle
        color: "white"
        font { family: "Franklin Gothic Medium"; pixelSize: 19 }
    }
    Image { source: c.img + "turnoff-flag.png"; x: c.width - 50; y: 2 }

    Repeater {
        model: [
            { key: "standby", label: c.tr.standBy, cx: 70 },
            { key: "off", label: c.tr.turnOffBtn, cx: 156 },
            { key: "restart", label: c.tr.restart, cx: 242 }
        ]
        delegate: Item {
            x: modelData.cx - 45; y: 70
            width: 90; height: 60
            Image {
                id: icon
                anchors.horizontalCenter: parent.horizontalCenter
                source: c.img + "to-" + modelData.key + "-" + (ma.pressed ? 1 : ma.containsMouse ? 2 : 0) + ".png"
            }
            Text {
                anchors { top: icon.bottom; topMargin: 6; horizontalCenter: parent.horizontalCenter }
                text: modelData.label
                color: "white"
                font { family: "Tahoma"; pixelSize: 11; bold: true }
            }
            MouseArea {
                id: ma
                anchors.fill: parent
                hoverEnabled: true
                onClicked: modelData.key === "standby" ? c.standBy() : modelData.key === "off" ? c.turnOff() : c.restart()
            }
        }
    }

    Image {
        x: c.width - 66 - 11; y: c.height - 21 - 11
        source: c.img + "cancel-" + (cma.pressed ? 2 : cma.containsMouse ? 1 : 0) + ".png"
        Text {
            anchors.centerIn: parent
            text: c.tr.cancel
            font { family: "Tahoma"; pixelSize: 11 }
        }
        MouseArea { id: cma; anchors.fill: parent; hoverEnabled: true; onClicked: c.cancel() }
    }
}
