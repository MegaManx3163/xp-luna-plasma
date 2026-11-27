// XP Start button + two-column Start menu (Plasma 6)
import QtQuick
import QtQuick.Layouts
import QtCore
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.plasma.private.kicker as Kicker
import org.kde.plasma.plasma5support as P5Support
import org.kde.coreaddons as KCoreAddons

PlasmoidItem {
    id: root

    preferredRepresentation: compactRepresentation
    Plasmoid.icon: "start-here"
    property bool allPrograms: false
    onExpandedChanged: () => { if (!root.expanded) { root.allPrograms = false; root.appsStack = [] } }

    // language: follow Plasma's UI language unless set to en / pt_BR in the widget config
    readonly property string lang: {
        const cfg = Plasmoid.configuration.language || "auto"
        const l = cfg !== "auto" ? cfg : ((Qt.uiLanguages && Qt.uiLanguages.length) ? Qt.uiLanguages[0] : Qt.locale().name)
        return l.toLowerCase().startsWith("pt") ? "pt" : "en"
    }
    // labels as in Windows XP (English / Brazilian Portuguese)
    readonly property var tr: (lang === "en") ? ({
        allPrograms: "All Programs", back: "Back", logOff: "Log Off", turnOff: "Turn Off Computer",
        restart: "Restart", searchHint: "Search programs and files",
        turnOffTitle: "Turn off computer", standBy: "Stand By", turnOffBtn: "Turn Off", cancel: "Cancel",
        docs: "My Documents", pics: "My Pictures", music: "My Music", computer: "My Computer",
        network: "My Network Places", control: "Control Panel", printers: "Printers and Faxes",
        help: "Help and Support", search: "Search", run: "Run..."
    }) : ({
        allPrograms: "Todos os programas", back: "Voltar", logOff: "Fazer logoff", turnOff: "Desligar o computador",
        restart: "Reiniciar", searchHint: "Pesquisar programas e arquivos",
        turnOffTitle: "Desligar o computador", standBy: "Em espera", turnOffBtn: "Desativar", cancel: "Cancelar",
        docs: "Meus documentos", pics: "Minhas imagens", music: "Minhas músicas", computer: "Meu computador",
        network: "Meus locais de rede", control: "Painel de controle", printers: "Impressoras e aparelhos de fax",
        help: "Ajuda e suporte", search: "Pesquisar", run: "Executar..."
    })

    readonly property string tahoma: "Tahoma"
    // per-variant colours from luna.msstyles [StartPanel.*] sections
    readonly property string variant: ["blue", "olive", "silver"].indexOf(Plasmoid.configuration.variant) >= 0
                                      ? Plasmoid.configuration.variant : "blue"
    readonly property string img: "../images/" + variant + "/"
    readonly property var vc: ({
        blue:   { progHot: "#3070D0", placesText: "#0A246A", placesHot: "#5096F8", nameShadow: "#09428B" },
        olive:  { progHot: "#859066", placesText: "#545F38", placesHot: "#5096F8", nameShadow: "#183802" },
        silver: { progHot: "#3070D0", placesText: "#0A246A", placesHot: "#5096F8", nameShadow: "#1F2226" }
    })[variant]
    readonly property color progText: "#373738"
    readonly property color progHot: vc.progHot
    readonly property color caption: "#808080"
    readonly property color placesText: vc.placesText
    readonly property color placesHot: vc.placesHot

    KCoreAddons.KUser { id: kuser }

    P5Support.DataSource {
        id: exe
        engine: "executable"
        connectedSources: []
        onNewData: (source, data) => disconnectSource(source)
    }
    function run(cmd) { exe.connectSource(cmd); root.expanded = false }
    function openUrl(u) { Qt.openUrlExternally(u); root.expanded = false }

    Kicker.RootModel {
        id: rootModel
        autoPopulate: false
        appletInterface: root
        flat: false
        sorted: true
        showSeparators: false
        showAllApps: false
        showRecentApps: false
        showRecentDocs: false
        showPowerSession: false
        Component.onCompleted: {
            favoritesModel.initForClient("org.local.xpstartmenu.favorites.instance-" + Plasmoid.id)
            if (favoritesModel.count < 1)
                favoritesModel.portOldFavorites(["preferred://browser", "preferred://mail"])
            refresh()
        }
    }
    Kicker.RunnerModel {
        id: runnerModel
        appletInterface: root
        favoritesModel: rootModel.favoritesModel
        mergeResults: true
        runners: ["krunner_services", "krunner_systemsettings", "krunner_sessions", "krunner_powerdevil",
                  "calculator", "unitconverter", "locations", "krunner_recentdocuments", "baloosearch"]
    }
    Kicker.RecentUsageModel {
        id: mfu
        shownItems: Kicker.RecentUsageModel.OnlyApps
        ordering: Kicker.RecentUsageModel.Popular
    }

    // ------------------------------------------------------------------ "Turn off computer" dialog
    PlasmaCore.Dialog {
        id: turnOffDialog
        visible: false
        location: PlasmaCore.Types.Floating
        backgroundHints: PlasmaCore.Dialog.NoBackground
        hideOnWindowDeactivate: true
        flags: Qt.WindowStaysOnTopHint
        mainItem: TurnOffContent {
            img: root.img
            tr: root.tr
            focus: true
            Keys.onEscapePressed: turnOffDialog.visible = false
            onCancel: turnOffDialog.visible = false
            onStandBy: { turnOffDialog.visible = false; root.run("systemctl suspend") }
            onTurnOff: { turnOffDialog.visible = false; root.run("touch \"${XDG_RUNTIME_DIR:-/tmp}/xp-luna-ending\"; qdbus6 org.kde.Shutdown /Shutdown org.kde.Shutdown.logoutAndShutdown") }
            onRestart: { turnOffDialog.visible = false; root.run("touch \"${XDG_RUNTIME_DIR:-/tmp}/xp-luna-ending\"; qdbus6 org.kde.Shutdown /Shutdown org.kde.Shutdown.logoutAndReboot") }
        }
        function openCentered() {
            const g = root.screenGeometry
            if (g && g.width > 0) {
                x = g.x + Math.round((g.width - mainItem.width) / 2)
                y = g.y + Math.round((g.height - mainItem.height) / 2)
            }
            visible = true
            requestActivate()
            mainItem.forceActiveFocus()
        }
    }

    // ------------------------------------------------------------------ Start button
    compactRepresentation: Item {
        id: button
        // the panel always leaves smallSpacing before its first applet; draw over it so the
        // button sits flush with the screen corner like XP's
        readonly property int inset: Kirigami.Units.smallSpacing
        readonly property real ratio: btnImg.implicitHeight > 0 ? btnImg.implicitWidth / btnImg.implicitHeight : 99 / 30
        readonly property int imgW: Math.round(height * ratio)
        Layout.minimumWidth: imgW - inset
        Layout.preferredWidth: imgW - inset
        Layout.maximumWidth: imgW - inset
        Layout.fillHeight: true
        Image {
            id: btnImg
            x: -button.inset
            width: button.imgW
            height: parent.height
            source: root.img + "start-" + ((root.expanded || ma.pressed) ? 2 : ma.containsMouse ? 1 : 0)
                    + "-" + root.lang + ".png"
            smooth: true
        }
        MouseArea {
            id: ma
            x: -button.inset
            width: button.imgW
            height: parent.height
            hoverEnabled: true
            onClicked: root.expanded = !root.expanded
        }
    }

    // ------------------------------------------------------------------ Start menu
    property var appsStack: []      // models for the right-hand list in All Programs

    component HotRow: Rectangle {
        id: row
        property alias hovered: rowMa.containsMouse
        property color hot: root.progHot
        signal activated()
        color: rowMa.containsMouse ? hot : "transparent"
        MouseArea { id: rowMa; anchors.fill: parent; hoverEnabled: true; onClicked: row.activated() }
    }

    fullRepresentation: Item {
        Layout.minimumWidth: 380
        Layout.preferredWidth: 380
        Layout.maximumWidth: 380
        Layout.minimumHeight: 440
        Layout.preferredHeight: 440
        Layout.maximumHeight: 440
        Keys.onEscapePressed: root.allPrograms ? root.allPrograms = false : root.expanded = false
        Connections {
            target: root
            function onExpandedChanged() {
                if (root.expanded) { search.text = ""; search.forceActiveFocus() }
            }
        }
        Component.onCompleted: search.forceActiveFocus()

        // --- user pane
        Image {
            id: userPane
            source: root.img + "userpane.png"
            width: 380; height: 64
            Image {
                id: tile
                source: root.img + "usertile.png"
                x: 6; y: 5; width: 55; height: 55
                Image {
                    anchors.centerIn: parent
                    width: 48; height: 48
                    source: kuser.faceIconUrl.toString().length ? kuser.faceIconUrl : ""
                    fillMode: Image.PreserveAspectCrop
                    smooth: true
                }
            }
            Text {
                x: tile.x + tile.width + 10 + 2; anchors.verticalCenterOffset: 2
                anchors.verticalCenter: parent.verticalCenter
                text: kuser.fullName || kuser.loginName
                color: root.vc.nameShadow
                font { family: "Franklin Gothic Medium"; pixelSize: 19 }
            }
            Text {
                x: tile.x + tile.width + 10
                anchors.verticalCenter: parent.verticalCenter
                text: kuser.fullName || kuser.loginName
                color: "white"
                font { family: "Franklin Gothic Medium"; pixelSize: 19 }
            }
        }

        // --- left column: pinned + most used + All Programs
        Image {
            id: progPane
            y: 64; width: 190; height: 336
            source: root.img + "left.png"
            visible: !root.allPrograms

            Column {
                x: 4; y: 6; width: 182
                visible: search.text.length === 0
                Repeater {
                    model: rootModel.favoritesModel
                    delegate: HotRow {
                        width: 182; height: 38
                        onActivated: { rootModel.favoritesModel.trigger(index, "", null); root.expanded = false }
                        Kirigami.Icon { id: fi; source: model.decoration; x: 4; width: 32; height: 32; anchors.verticalCenter: parent.verticalCenter }
                        Column {
                            anchors { left: fi.right; leftMargin: 6; right: parent.right; verticalCenter: parent.verticalCenter }
                            Text { width: parent.width; elide: Text.ElideRight; text: model.display
                                   color: parent.parent.hovered ? "white" : root.progText
                                   font { family: root.tahoma; pixelSize: 11; bold: true } }
                            Text { width: parent.width; elide: Text.ElideRight; text: model.description || ""
                                   visible: text.length > 0
                                   color: parent.parent.hovered ? "white" : root.caption
                                   font { family: root.tahoma; pixelSize: 11 } }
                        }
                    }
                }
                Item { width: 182; height: 10
                       Image { anchors.centerIn: parent; source: root.img + "sep-prog.png" } }
                ListView {
                    width: 182
                    height: 336 - 6 - 30 - 30 - y
                    clip: true
                    interactive: false
                    model: mfu
                    delegate: HotRow {
                        width: 182; height: 36
                        onActivated: { mfu.trigger(index, "", null); root.expanded = false }
                        Kirigami.Icon { id: mi; source: model.decoration; x: 4; width: 32; height: 32; anchors.verticalCenter: parent.verticalCenter }
                        Text { anchors { left: mi.right; leftMargin: 6; right: parent.right; verticalCenter: parent.verticalCenter }
                               elide: Text.ElideRight; text: model.display
                               color: parent.hovered ? "white" : root.progText
                               font { family: root.tahoma; pixelSize: 11 } }
                    }
                }
            }

            // search results (replace pinned / most used while typing)
            ListView {
                id: results
                x: 4; y: 6; width: 182; height: 336 - 6 - 30 - 30
                visible: search.text.length > 0
                clip: true
                model: runnerModel.count > 0 ? runnerModel.modelForRow(0) : null
                delegate: HotRow {
                    width: results.width; height: 30
                    color: (hovered || (index === 0 && !results.hoverSeen)) ? root.progHot : "transparent"
                    onHoveredChanged: if (hovered) results.hoverSeen = true
                    onActivated: { results.model.trigger(index, "", null); root.expanded = false }
                    Kirigami.Icon { id: ri; source: model.decoration; x: 4; width: 24; height: 24; anchors.verticalCenter: parent.verticalCenter }
                    Text { anchors { left: ri.right; leftMargin: 6; right: parent.right; verticalCenter: parent.verticalCenter }
                           elide: Text.ElideRight; text: model.display
                           color: (parent.hovered || (index === 0 && !results.hoverSeen)) ? "white" : root.progText
                           font { family: root.tahoma; pixelSize: 11 } }
                }
                property bool hoverSeen: false
            }

            Rectangle {
                id: searchBox
                x: 8; y: 336 - 30 - 28; width: 174; height: 22
                color: "white"
                border.color: search.activeFocus ? "#316AC5" : "#7F9DB9"
                Kirigami.Icon { id: si; source: "system-search"; width: 16; height: 16
                                anchors { left: parent.left; leftMargin: 4; verticalCenter: parent.verticalCenter } }
                TextInput {
                    id: search
                    anchors { left: si.right; leftMargin: 4; right: parent.right; rightMargin: 4; verticalCenter: parent.verticalCenter }
                    font { family: root.tahoma; pixelSize: 11 }
                    clip: true
                    selectByMouse: true
                    onTextChanged: { results.hoverSeen = false; runnerModel.query = text }
                    onAccepted: if (results.model && results.count > 0) { results.model.trigger(0, "", null); root.expanded = false }
                    Keys.onEscapePressed: (event) => { if (text.length) { text = ""; event.accepted = true } else { event.accepted = false } }
                    Text {
                        visible: !search.text.length
                        anchors.verticalCenter: parent.verticalCenter
                        text: root.tr.searchHint
                        color: "#8C8C8C"
                        font { family: root.tahoma; pixelSize: 11; italic: true }
                    }
                }
            }

            // "All Programs"
            Image {
                y: 336 - 30; width: 190; height: 30
                source: root.img + "moreprog.png"
                Image { anchors.horizontalCenter: parent.horizontalCenter; y: 0; source: root.img + "sep-prog.png" }
                HotRow {
                    id: more
                    anchors { fill: parent; leftMargin: 4; rightMargin: 4; topMargin: 4; bottomMargin: 3 }
                    onActivated: root.allPrograms = true
                    Row {
                        anchors.centerIn: parent
                        spacing: 8
                        Text { text: root.tr.allPrograms; anchors.verticalCenter: parent.verticalCenter
                               color: more.hovered ? "white" : root.progText
                               font { family: root.tahoma; pixelSize: 11; bold: true } }
                        Image { source: more.hovered ? root.img + "arrow-hot.png" : root.img + "arrow.png"
                                width: 16; height: 24; anchors.verticalCenter: parent.verticalCenter }
                    }
                }
            }
        }

        // --- right column: places
        Image {
            id: placesPane
            x: 190; y: 64; width: 190; height: 336
            source: root.img + "right.png"
            visible: !root.allPrograms

            ListModel {
                id: places
                ListElement { label: "docs"; icon: "folder-documents"; bold: true; act: "docs" }
                ListElement { label: "pics"; icon: "folder-pictures"; bold: true; act: "pics" }
                ListElement { label: "music"; icon: "folder-music"; bold: true; act: "music" }
                ListElement { label: "computer"; icon: "computer"; bold: true; act: "computer" }
                ListElement { label: "network"; icon: "folder-network"; bold: false; act: "network" }
                ListElement { label: "-"; icon: ""; bold: false; act: "" }
                ListElement { label: "control"; icon: "preferences-system"; bold: false; act: "control" }
                ListElement { label: "printers"; icon: "printer"; bold: false; act: "printers" }
                ListElement { label: "-"; icon: ""; bold: false; act: "" }
                ListElement { label: "help"; icon: "help-contents"; bold: false; act: "help" }
                ListElement { label: "search"; icon: "system-search"; bold: false; act: "search" }
                ListElement { label: "run"; icon: "system-run"; bold: false; act: "run" }
            }
            function doPlace(act) {
                const loc = (l) => StandardPaths.writableLocation(l)
                switch (act) {
                case "docs": root.openUrl(loc(StandardPaths.DocumentsLocation)); break
                case "pics": root.openUrl(loc(StandardPaths.PicturesLocation)); break
                case "music": root.openUrl(loc(StandardPaths.MusicLocation)); break
                case "computer": root.run("dolphin --new-window /"); break
                case "network": root.run("dolphin --new-window remote:/"); break
                case "control": root.run("systemsettings"); break
                case "printers": root.run("systemsettings kcm_printer_manager"); break
                case "help": root.run("khelpcenter"); break
                case "search": root.run("krunner"); break
                case "run": root.run("krunner"); break
                }
            }
            Column {
                x: 6; y: 6; width: 178
                Repeater {
                    model: places
                    delegate: Item {
                        width: 178
                        height: model.label === "-" ? 9 : 30
                        Image { visible: model.label === "-"; anchors.centerIn: parent; source: root.img + "sep-places.png" }
                        HotRow {
                            visible: model.label !== "-"
                            anchors.fill: parent
                            hot: root.placesHot
                            onActivated: placesPane.doPlace(model.act)
                            Kirigami.Icon { id: pi; source: model.icon; x: 4; width: 24; height: 24; anchors.verticalCenter: parent.verticalCenter }
                            Text { anchors { left: pi.right; leftMargin: 6; right: parent.right; verticalCenter: parent.verticalCenter }
                                   elide: Text.ElideRight; text: root.tr[model.label] || model.label
                                   color: parent.hovered ? "white" : root.placesText
                                   font { family: root.tahoma; pixelSize: 11; bold: model.bold } }
                        }
                    }
                }
            }
        }

        // --- All Programs (opens inside the menu: categories | entries)
        Rectangle {
            visible: root.allPrograms
            y: 64; width: 380; height: 336
            color: "white"
            border.color: "#7A96DF"

            ListView {
                id: cats
                x: 1; y: 1; width: 170; height: parent.height - 2
                clip: true
                model: rootModel
                currentIndex: -1
                delegate: HotRow {
                    width: cats.width; height: 24
                    hot: root.placesHot
                    color: (hovered || cats.currentIndex === index) ? root.placesHot : "transparent"
                    onActivated: {
                        cats.currentIndex = index
                        if (model.hasChildren) root.appsStack = [rootModel.modelForRow(index)]
                        else { rootModel.trigger(index, "", null); root.expanded = false }
                    }
                    onHoveredChanged: if (hovered && model.hasChildren) { cats.currentIndex = index; root.appsStack = [rootModel.modelForRow(index)] }
                    Kirigami.Icon { id: ci; source: model.decoration; x: 4; width: 16; height: 16; anchors.verticalCenter: parent.verticalCenter }
                    Text { anchors { left: ci.right; leftMargin: 6; right: parent.right; rightMargin: 14; verticalCenter: parent.verticalCenter }
                           elide: Text.ElideRight; text: model.display
                           color: (parent.hovered || cats.currentIndex === index) ? "white" : "black"
                           font { family: root.tahoma; pixelSize: 11 } }
                    Text { visible: model.hasChildren; text: "▸"; anchors { right: parent.right; rightMargin: 4; verticalCenter: parent.verticalCenter }
                           color: (parent.hovered || cats.currentIndex === index) ? "white" : "black" }
                }
            }
            Rectangle { x: cats.width + 1; y: 1; width: 1; height: parent.height - 2; color: "#D4D0C8" }
            ListView {
                id: apps
                x: cats.width + 3; y: 1; width: parent.width - x - 1; height: parent.height - 2
                clip: true
                readonly property var current: root.appsStack.length ? root.appsStack[root.appsStack.length - 1] : null
                model: current
                delegate: HotRow {
                    width: apps.width; height: 24
                    hot: root.placesHot
                    onActivated: {
                        if (model.hasChildren) root.appsStack = root.appsStack.concat([apps.current.modelForRow(index)])
                        else { apps.current.trigger(index, "", null); root.expanded = false }
                    }
                    Kirigami.Icon { id: ai; source: model.decoration; x: 4; width: 16; height: 16; anchors.verticalCenter: parent.verticalCenter }
                    Text { anchors { left: ai.right; leftMargin: 6; right: parent.right; rightMargin: 14; verticalCenter: parent.verticalCenter }
                           elide: Text.ElideRight; text: model.display
                           color: parent.hovered ? "white" : "black"
                           font { family: root.tahoma; pixelSize: 11 } }
                    Text { visible: model.hasChildren; text: "▸"; anchors { right: parent.right; rightMargin: 4; verticalCenter: parent.verticalCenter }
                           color: parent.hovered ? "white" : "black" }
                }
            }
        }

        // --- log off bar
        Image {
            y: 400; width: 380; height: 40
            source: root.img + "logoff.png"
            Row {
                anchors { right: parent.right; rightMargin: 10; verticalCenter: parent.verticalCenter; verticalCenterOffset: -1 }
                spacing: 14
                Repeater {
                    model: [
                        { label: root.allPrograms ? root.tr.back : root.tr.logOff, img: "logoff-key", cmd: "logout" },
                        { label: root.tr.turnOff, img: "turnoff", cmd: "shutdown" }
                    ]
                    delegate: Item {
                        width: lrow.implicitWidth
                        height: lrow.implicitHeight
                        Row {
                            id: lrow
                            spacing: 4
                            Image { id: li; width: 24; height: 24
                                    source: root.img + modelData.img + (lma.containsMouse ? "-hot" : "") + ".png" }
                            Text { text: modelData.label; color: "white"; anchors.verticalCenter: li.verticalCenter
                                   font { family: root.tahoma; pixelSize: 11 } }
                        }
                        MouseArea {
                            id: lma
                            anchors.fill: parent
                            hoverEnabled: true
                            onClicked: {
                                if (modelData.cmd === "logout" && root.allPrograms) { root.allPrograms = false; return }
                                if (modelData.cmd === "shutdown") { root.expanded = false; turnOffDialog.openCentered(); return }
                                root.run("qdbus6 org.kde.LogoutPrompt /LogoutPrompt org.kde.LogoutPrompt.promptLogout")
                            }
                        }
                    }
                }
            }
        }
    }
}
