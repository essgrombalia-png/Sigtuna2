#!/usr/bin/env python3
"""Bygger Morgonhjulet som
   1) en fristående HTML-fil (allt inbakat: CSS, JS, typsnitt, logotyper, ikon)
   2) en riktig iPad/iPhone-app (Swift Playgrounds / Xcode-paket, .swiftpm)

Användning:  python3 build.py <mapp med webbappen> <utmapp> <AppIcon.png>
Kör om skriptet när du har ändrat index.html, style.css eller script.js.
"""
import base64, json, pathlib, re, shutil, sys, textwrap

src = pathlib.Path(sys.argv[1])
out = pathlib.Path(sys.argv[2])
app_icon = pathlib.Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)


def data_uri(path, mime):
    return f"data:{mime};base64," + base64.b64encode((src / path).read_bytes()).decode()


# ---------- 1. Fristående HTML ----------
html = (src / "index.html").read_text(encoding="utf-8")
css = (src / "style.css").read_text(encoding="utf-8")
js = (src / "script.js").read_text(encoding="utf-8")

# Typsnitt som data-URI
css = re.sub(r"url\('(fonts/[^']+\.woff2)'\)",
             lambda m: f"url('{data_uri(m.group(1), 'font/woff2')}')", css)

# Service worker behövs inte – allt ligger redan i filen
sw_start = js.index("  // Service worker sparar hela appen")
sw_end = js.index("\n})();", sw_start)
js = js[:sw_start] + "  // (Fristående version: allt är inbakat, ingen service worker behövs.)\n" + js[sw_end:]

assert "</script" not in js and "</style" not in css

def must_replace(text, old, new):
    assert old in text, f"hittade inte: {old!r}"
    return text.replace(old, new)

html = must_replace(html, '<link rel="icon" href="icon.svg" type="image/svg+xml">',
                    f'<link rel="icon" href="{data_uri("icon.svg", "image/svg+xml")}" type="image/svg+xml">')
html = must_replace(html, '  <link rel="apple-touch-icon" href="icon-180.png">\n', '')
html = must_replace(html, '  <link rel="manifest" href="manifest.webmanifest">\n', '')
html = re.sub(r'  <link rel="preload" href="fonts/[^"]+" as="font"[^>]*>\n', '', html)
html = html.replace("  <!-- Typsnitten ligger lokalt i /fonts – ingen internetanslutning behövs -->\n",
                    "  <!-- Allt (typsnitt, logotyper, CSS och JS) är inbakat i den här filen -->\n")
html = must_replace(html, '<link rel="stylesheet" href="style.css">', "<style>\n" + css + "\n</style>")
html = must_replace(html, 'src="logo-dark.png"', f'src="{data_uri("logo-dark.png", "image/png")}"')
html = must_replace(html, '<script src="script.js" defer></script>', "<script>\n" + js + "\n</script>")
assert not re.search(r'(src|href)="(?!data:|#)[^"]+"', html), "en extern fil finns kvar"

(out / "Morgonhjulet.html").write_text(html, encoding="utf-8")

# ---------- 2. iPad-app (.swiftpm) ----------
pkg = out / "Morgonhjulet.swiftpm"
if pkg.exists():
    shutil.rmtree(pkg)
pkg.mkdir()

(pkg / "Package.swift").write_text(textwrap.dedent('''\
    // swift-tools-version: 5.8

    import PackageDescription
    import AppleProductTypes

    let package = Package(
        name: "Morgonhjulet",
        platforms: [
            .iOS("16.0")
        ],
        products: [
            .iOSApplication(
                name: "Morgonhjulet",
                targets: ["AppModule"],
                bundleIdentifier: "se.sigtuna.morgonhjulet",
                teamIdentifier: "",
                displayVersion: "1.0",
                bundleVersion: "1",
                appIcon: .asset("AppIcon"),
                accentColor: .presetColor(.blue),
                supportedDeviceFamilies: [
                    .pad,
                    .phone
                ],
                supportedInterfaceOrientations: [
                    .portrait,
                    .landscapeRight,
                    .landscapeLeft,
                    .portraitUpsideDown(.when(deviceFamilies: [.pad]))
                ]
            )
        ],
        targets: [
            .executableTarget(
                name: "AppModule",
                path: "."
            )
        ]
    )
    '''), encoding="utf-8")

(pkg / "MorgonhjuletApp.swift").write_text(textwrap.dedent('''\
    // Morgonhjulet · Sigtuna kommun
    // En riktig iPad/iPhone-app: hela webbappen ligger inbakad (WebContent.swift)
    // och visas i en WKWebView. Ingen Safari och inget internet behövs.

    import SwiftUI
    import WebKit
    import UIKit

    @main
    struct MorgonhjuletApp: App {
        var body: some Scene {
            WindowGroup {
                MorgonhjuletView()
                    .ignoresSafeArea()
                    .background(Color(uiColor: .morgonBakgrund).ignoresSafeArea())
            }
        }
    }

    extension UIColor {
        /// Samma blå som fältet i appen (#004a99 ljust, #0b3a7a mörkt) – ingen vit blixt vid start.
        static let morgonBakgrund = UIColor { trait in
            trait.userInterfaceStyle == .dark
                ? UIColor(red: 11 / 255, green: 58 / 255, blue: 122 / 255, alpha: 1)
                : UIColor(red: 0, green: 74 / 255, blue: 153 / 255, alpha: 1)
        }
    }

    struct MorgonhjuletView: UIViewRepresentable {
        func makeCoordinator() -> Coordinator { Coordinator() }

        func makeUIView(context: Context) -> WKWebView {
            let config = WKWebViewConfiguration()
            config.websiteDataStore = .default()          // sparar inställningar och räknare mellan starter
            config.allowsInlineMediaPlayback = true
            config.mediaTypesRequiringUserActionForPlayback = []

            // Vibration i webbappen (navigator.vibrate) -> iPhonens/iPadens haptik
            let content = WKUserContentController()
            content.add(context.coordinator, name: "haptic")
            content.addUserScript(WKUserScript(
                source: """
                navigator.vibrate = function (p) {
                  try { window.webkit.messageHandlers.haptic.postMessage(Array.isArray(p) ? p.length : 1); } catch (e) {}
                  return true;
                };
                """,
                injectionTime: .atDocumentStart,
                forMainFrameOnly: true))
            config.userContentController = content

            let webView = WKWebView(frame: .zero, configuration: config)
            webView.isOpaque = false
            webView.backgroundColor = .morgonBakgrund
            webView.scrollView.backgroundColor = .morgonBakgrund
            webView.scrollView.contentInsetAdjustmentBehavior = .never   // CSS sköter safe area (viewport-fit=cover)
            webView.allowsLinkPreview = false
            webView.allowsBackForwardNavigationGestures = false
            webView.navigationDelegate = context.coordinator

            // ".invalid" är en reserverad adress som aldrig går ut på nätet –
            // den ger bara sidan ett fast ursprung så att localStorage sparas.
            webView.loadHTMLString(WebContent.html, baseURL: URL(string: "https://morgonhjulet.invalid/"))
            return webView
        }

        func updateUIView(_ uiView: WKWebView, context: Context) {}

        final class Coordinator: NSObject, WKScriptMessageHandler, WKNavigationDelegate {
            private let haptic = UIImpactFeedbackGenerator(style: .medium)

            func userContentController(_ controller: WKUserContentController, didReceive message: WKScriptMessage) {
                haptic.impactOccurred()
            }

            // Om webbsidans process stängs av systemet i bakgrunden: ladda om i stället för en tom skärm
            func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
                webView.loadHTMLString(WebContent.html, baseURL: URL(string: "https://morgonhjulet.invalid/"))
            }
        }
    }
    '''), encoding="utf-8")

b64 = base64.b64encode(html.encode("utf-8")).decode()
lines = "\n".join(b64[i:i + 100] for i in range(0, len(b64), 100))
(pkg / "WebContent.swift").write_text(
    "// GENERERAD FIL – redigera inte för hand.\n"
    "// Innehåller hela Morgonhjulet (HTML, CSS, JS, typsnitt och logotyper) som base64.\n"
    "// Skapa om den med build.py när webbappen ändras.\n\n"
    "import Foundation\n\n"
    "enum WebContent {\n"
    "    static let html: String = {\n"
    "        let data = Data(base64Encoded: encoded, options: .ignoreUnknownCharacters) ?? Data()\n"
    "        return String(decoding: data, as: UTF8.self)\n"
    "    }()\n\n"
    "    private static let encoded = \"\"\"\n" + lines + "\n\"\"\"\n"
    "}\n", encoding="utf-8")

assets = pkg / "Assets.xcassets"
icon_set = assets / "AppIcon.appiconset"
icon_set.mkdir(parents=True)
(assets / "Contents.json").write_text(json.dumps({"info": {"author": "xcode", "version": 1}}, indent=2))
shutil.copy(app_icon, icon_set / "AppIcon.png")
(icon_set / "Contents.json").write_text(json.dumps({
    "images": [{"filename": "AppIcon.png", "idiom": "universal", "platform": "ios", "size": "1024x1024"}],
    "info": {"author": "xcode", "version": 1}}, indent=2))

print("Klart:", out / "Morgonhjulet.html", f"({len(html)//1024} kB)", "och", pkg)
