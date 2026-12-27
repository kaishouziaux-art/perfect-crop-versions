import AppKit
// Un témoin : la plus petite application possible qui ouvre la fenêtre d'enregistrement de macOS.
let debut = Date()
func dis(_ s: String) { print(String(format: "%6.2f s  ", Date().timeIntervalSince(debut)) + s); fflush(stdout) }
class D: NSObject, NSApplicationDelegate {
    var w: NSWindow!
    func applicationDidFinishLaunching(_ n: Notification) {
        w = NSWindow(contentRect: NSRect(x: 300, y: 300, width: 700, height: 420), styleMask: [.titled, .closable], backing: .buffered, defer: false)
        w.title = "Témoin"; w.makeKeyAndOrderFront(nil); NSApp.activate(ignoringOtherApps: true)
        DispatchQueue.main.asyncAfter(deadline: .now() + 1.5) { self.ouvre() }
        DispatchQueue.global().asyncAfter(deadline: .now() + 170) { dis("trop long"); exit(3) }
    }
    func ouvre() {
        dis("avant +savePanel")
        let o = (NSSavePanel.self as AnyObject).perform(NSSelectorFromString("savePanel"))
        guard let p = o?.takeUnretainedValue() as? NSSavePanel else { dis("+savePanel rend rien"); exit(2) }
        dis("+savePanel rend \(type(of: p))")
        p.nameFieldStringValue = "essai du témoin"
        p.beginSheetModal(for: w) { r in dis("répondu \(r.rawValue) \(p.url?.path ?? "-")"); exit(0) }
        dis("beginSheetModal revenu")
        DispatchQueue.main.asyncAfter(deadline: .now() + 6) { dis("feuille \(self.w.attachedSheet.map { "\($0.frame) visible \($0.isVisible)" } ?? "aucune")") }
        DispatchQueue.main.asyncAfter(deadline: .now() + 9) { p.cancel(nil) }
    }
}
let a = NSApplication.shared; a.setActivationPolicy(.regular); let d = D(); a.delegate = d; a.run()
