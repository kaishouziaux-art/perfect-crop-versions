// Souris et clavier d'essai : souris <commande> [arguments]... , plusieurs à la suite, séparées par une virgule.
import Cocoa
let src = CGEventSource(stateID: .hidSystemState)
var org = CGPoint.zero
func p(_ x: String, _ y: String) -> CGPoint { CGPoint(x: org.x + Double(x)!, y: org.y + Double(y)!) }
/// La plus grande fenêtre de l'application : son coin devient l'origine des positions.
func window() {
    let l = CGWindowListCopyWindowInfo([.optionOnScreenOnly], kCGNullWindowID) as? [[String: Any]] ?? []
    var best = CGRect.zero
    for w in l where (w[kCGWindowOwnerName as String] as? String ?? "").hasPrefix("Perfect Crop") || (w[kCGWindowOwnerName as String] as? String) == "perfect-crop" {
        if let d = w[kCGWindowBounds as String] as? NSDictionary, let r = CGRect(dictionaryRepresentation: d), r.width * r.height > best.width * best.height, (w[kCGWindowLayer as String] as? Int) == 0 { best = r }
    }
    org = best.origin
    print("fenêtre", Int(best.minX), Int(best.minY), Int(best.width), Int(best.height))
}
// Toutes les fenêtres à l'écran du logiciel et du service de macOS qui montre les fichiers.
func liste() {
    let all = CGWindowListCopyWindowInfo([.optionAll], kCGNullWindowID) as? [[String: Any]] ?? []
    for w in all {
        let o = w[kCGWindowOwnerName as String] as? String ?? ""
        if o.contains("Perfect") || o.contains("perfect") || o.lowercased().contains("panel") {
            print("  ", o, w[kCGWindowLayer as String] ?? "", w[kCGWindowIsOnscreen as String] ?? "cachée", w[kCGWindowBounds as String] ?? "", w[kCGWindowAlpha as String] ?? "")
        }
    }
}
func nap(_ s: Double) { usleep(UInt32(s * 1e6)) }
func mouse(_ t: CGEventType, _ at: CGPoint, _ b: CGMouseButton = .left, _ n: Int64 = 1, _ f: CGEventFlags = []) {
    let e = CGEvent(mouseEventSource: src, mouseType: t, mouseCursorPosition: at, mouseButton: b)!
    e.setIntegerValueField(.mouseEventClickState, value: n)
    e.flags = f
    e.post(tap: .cghidEventTap)
}
func glide(_ a: CGPoint, _ b: CGPoint, _ t: CGEventType, _ f: CGEventFlags = [], _ n: Int = 24) {
    for i in 1...n {
        let k = Double(i) / Double(n)
        mouse(t, CGPoint(x: a.x + (b.x - a.x) * k, y: a.y + (b.y - a.y) * k), .left, 1, f)
        nap(0.012)
    }
}
func flags(_ s: String) -> CGEventFlags {
    var f: CGEventFlags = []
    if s.contains("cmd") { f.insert(.maskCommand) }
    if s.contains("shift") { f.insert(.maskShift) }
    if s.contains("alt") { f.insert(.maskAlternate) }
    if s.contains("ctrl") { f.insert(.maskControl) }
    return f
}
func key(_ c: CGKeyCode, _ f: CGEventFlags) {
    for down in [true, false] {
        let e = CGEvent(keyboardEventSource: src, virtualKey: c, keyDown: down)!
        e.flags = f
        e.post(tap: .cghidEventTap)
        nap(0.03)
    }
}
/// Un texte, signe par signe, comme un clavier.
func type(_ s: String) {
    for c in s {
        let u = Array(String(c).utf16)
        for down in [true, false] {
            let e = CGEvent(keyboardEventSource: src, virtualKey: 0, keyDown: down)!
            e.flags = []
            e.keyboardSetUnicodeString(stringLength: u.count, unicodeString: u)
            e.post(tap: .cghidEventTap)
            nap(0.02)
        }
    }
}
var last = CGEvent(source: nil)!.location
for c in CommandLine.arguments.dropFirst().joined(separator: " ").split(separator: ",") {
    let a = c.split(separator: " ").map(String.init)
    let f = flags(a.dropFirst().joined(separator: " "))
    switch a[0] {
    case "va": glide(last, p(a[1], a[2]), .mouseMoved); last = p(a[1], a[2])
    case "clic": last = p(a[1], a[2]); mouse(.mouseMoved, last); nap(0.15); mouse(.leftMouseDown, last, .left, 1, f); nap(0.06); mouse(.leftMouseUp, last, .left, 1, f)
    case "double": last = p(a[1], a[2]); mouse(.mouseMoved, last); nap(0.15)
        for n in 1...2 { mouse(.leftMouseDown, last, .left, Int64(n)); nap(0.04); mouse(.leftMouseUp, last, .left, Int64(n)); nap(0.05) }
    case "droit": last = p(a[1], a[2]); mouse(.mouseMoved, last); nap(0.15); mouse(.rightMouseDown, last, .right); nap(0.06); mouse(.rightMouseUp, last, .right)
    case "tire": let b = p(a[3], a[4]); last = p(a[1], a[2]); mouse(.mouseMoved, last); nap(0.15); mouse(.leftMouseDown, last, .left, 1, f); nap(0.1)
        glide(last, b, .leftMouseDragged, f); nap(0.1); mouse(.leftMouseUp, b, .left, 1, f); last = b
    case "roule": last = p(a[1], a[2]); mouse(.mouseMoved, last); nap(0.1)
        for _ in 0..<12 {
            let e = CGEvent(scrollWheelEvent2Source: src, units: a.contains("lignes") ? .line : .pixel, wheelCount: 2, wheel1: Int32(a[4])!, wheel2: Int32(a[3])!, wheel3: 0)!
            e.flags = f
            e.post(tap: .cghidEventTap); nap(0.016)
        }
    case "touche": key(CGKeyCode(a[1])!, f)
    case "fen": window()
    case "tape": type(a.dropFirst().joined(separator: " "))
    case "liste": liste()
    case "dort": nap(Double(a[1])!)
    default: print("inconnu", a)
    }
    nap(0.05)
}
