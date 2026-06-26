import QtQuick 2.12
import QtQuick.Controls 2.12
import QtQuick.Window 2.12
import com.kdab.cxx_qt.demo 1.0

Window {
    visible: true
    width: 300
    height: 400
    title: qsTr("Cxx-Qt Calculator")
    
    MyObject {
        id: myObject
    }

    Column {
        anchors.fill: parent
        anchors.margins: 10
        spacing: 10
        
        Text {
            width: parent.width
            height: 50
            text: myObject.display
            font.pixelSize: 40
            color: "black"
            horizontalAlignment: Text.AlignRight
            verticalAlignment: Text.AlignVCenter
        }
        
        Grid {
            columns: 4
            spacing: 10
            
            Button { text: "7"; width: 60; height: 60 }
            Button { text: "8"; width: 60; height: 60 }
            Button { text: "9"; width: 60; height: 60 }
            Button { text: "/"; width: 60; height: 60 }
            
            Button { text: "4"; width: 60; height: 60 }
            Button { text: "5"; width: 60; height: 60 }
            Button { text: "6"; width: 60; height: 60 }
            Button { text: "*"; width: 60; height: 60 }
            
            Button { text: "1"; width: 60; height: 60 }
            Button { text: "2"; width: 60; height: 60 }
            Button { text: "3"; width: 60; height: 60 }
            Button { text: "-"; width: 60; height: 60 }
            
            Button { text: "0"; width: 60; height: 60 }
            Button { text: "."; width: 60; height: 60 }
            Button { text: "="; width: 60; height: 60 }
            Button { text: "+"; width: 60; height: 60 }
        }
    }
}
