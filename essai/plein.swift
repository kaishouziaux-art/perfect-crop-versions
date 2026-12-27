import AppKit
// Un témoin : une fenêtre toute simple passe en plein écran, puis en revient. L'application dessine-t-elle toujours ?
let debut = Date()
func dis(_ s: String) { print(String(format: "%6.2f s  ", Date().timeIntervalSince(debut)) + s); fflush(stdout) }
class V: NSView {
    var n = 0
    override func draw(_ r: NSRect) {
        [NSColor.systemOrange, .systemTeal, .systemPurple][n % 3].setFill(); bounds.fill()
        ("\(n)" as NSString).draw(at: NSPoint(x: 60, y: 60), withAttributes: [.font: NSFont.boldSystemFont(ofSize: 160), .foregroundColor: NSColor.white])
    }
}
class D: NSObject, NSApplicationDelegate, NSWindowDelegate {
    var w: NSWindow!; var v = V()
    func applicationDidFinishLaunching(_ n: Notification) {
        w = NSWindow(contentRect: NSRect(x: 300, y: 300, width: 700, height: 420), styleMask: [.titled, .closable, .resizable], backing: .buffered, defer: false)
        w.title = "Plein écran"; w.contentView = v; w.collectionBehavior = [.fullScreenPrimary]; w.delegate = self
        w.makeKeyAndOrderFront(nil); NSApp.activate(ignoringOtherApps: true)
        Timer.scheduledTimer(withTimeInterval: 1, repeats: true) { _ in self.v.n += 1; self.v.needsDisplay = true }
        DispatchQueue.main.asyncAfter(deadline: .now() + 3) { dis("demande"); self.w.toggleFullScreen(nil) }
        DispatchQueue.main.asyncAfter(deadline: .now() + 14) { dis("retour, plein écran : \(self.w.styleMask.contains(.fullScreen))"); self.w.toggleFullScreen(nil) }
        DispatchQueue.main.asyncAfter(deadline: .now() + 24) { dis("fin, \(self.w.frame), plein écran : \(self.w.styleMask.contains(.fullScreen))"); exit(0) }
    }
    func windowWillEnterFullScreen(_ n: Notification) { dis("entre") }
    func windowDidEnterFullScreen(_ n: Notification) { dis("est entrée, \(w.frame)") }
    func windowWillExitFullScreen(_ n: Notification) { dis("sort") }
    func windowDidExitFullScreen(_ n: Notification) { dis("est sortie, \(w.frame)") }
    func windowDidFailToEnterFullScreen(_ w: NSWindow) { dis("macOS refuse d'entrer") }
}
let a = NSApplication.shared; a.setActivationPolicy(.regular); let d = D(); a.delegate = d; a.run()
