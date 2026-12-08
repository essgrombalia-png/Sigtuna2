# Morgonhjulet som riktig iPad-app

Morgonhjulet finns här som en riktig app, **Morgonhjulet.swiftpm**. Hela appen ligger inuti den: typsnitt, logotyper, hjulet, energiboosten och ljudet. Den öppnas utan Safari och behöver aldrig internet.

## Alternativ A – direkt på iPaden (gratis, ingen Mac)
1. Installera **Swift Playgrounds** från App Store (gratis, från Apple).
2. Lägg zip-filen i appen **Filer** och tryck på den så packas den upp.
3. Tryck på **Morgonhjulet.swiftpm**. Projektet öppnas i Swift Playgrounds.
4. Tryck på **▶︎ Kör**. Appen startar i helskärm.

Appen körs inifrån Swift Playgrounds. Vill du ha en egen ikon på hemskärmen, se alternativ B.

## Alternativ B – egen ikon på hemskärmen
- **Med Mac:** Öppna `Morgonhjulet.swiftpm` i Xcode, koppla in iPaden, välj den som mål och tryck på ▶︎. Med ett vanligt Apple-ID fungerar appen i 7 dagar. Med Apple Developer Program fungerar den i ett år, och du kan också dela den via TestFlight.
- **Från iPaden:** I Swift Playgrounds finns **Ladda upp till App Store Connect** (kräver Apple Developer Program). Därefter installeras appen via TestFlight.
- **Kommunens iPads:** IT kan dela ut appen till alla enheter som en *custom app* via Apple Business Manager och MDM (t.ex. Intune eller Jamf).

## Bra att veta
- Inställningar, ljus/mörkt läge och snurräknaren sparas i appen mellan starterna.
- Vibrationen i webbversionen blir iPadens/iPhonens haptik.
- `bundleIdentifier` står i `Package.swift` (`se.sigtuna.morgonhjulet`). Ändra den om den krockar med något annat.

## Morgonhjulet.html
Det här är hela appen i en enda fil, utan några andra filer bredvid. Öppna den i valfri webbläsare på en dator så fungerar den helt utan nät.

## Ändra budskap eller design
1. Redigera filerna i mappen `webbapp/` (budskapen finns i `SEGMENTS` överst i `script.js`).
2. Kör `python3 build.py webbapp . webbapp/AppIcon.png` i den här mappen.
   Då skapas `Morgonhjulet.html` och `Morgonhjulet.swiftpm/WebContent.swift` på nytt.
3. Höj `bundleVersion` i `Package.swift` och kör appen igen.

Webbversionen i `webbapp/` fungerar fortfarande som förut via GitHub Pages: Safari → Dela → Lägg till på hemskärmen.
