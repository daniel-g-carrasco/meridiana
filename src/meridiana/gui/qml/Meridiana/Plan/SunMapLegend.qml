import QtQuick
import Meridiana.Theme
import Meridiana.Controls as M

M.MapLegend {
    required property var sun
    readonly property var data: sun ? sun.legend : ({})
    visible: !!data.visible
    title: data.title || ""
    limits: data.limits || []
    notes: data.notes || []
    colors: (data.tones || []).map(t => Theme.colors.sun_map[data.scale + "_" + t])
}
