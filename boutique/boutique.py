"""boutique.py <dossier de l'application> <sortie.msix> --nom … --editeur … --affichage … [--version 1.6.0] [--pri resources.pri]
boutique.py --images <dossier>

Fait le paquet que demande le Microsoft Store, sans Windows. La boutique le signe elle-même : ceux qui l'installent de là n'ont aucune alerte.

--nom, --editeur et --affichage viennent du compte, page « Identité du produit » : Package/Identity/Name, Package/Identity/Publisher (CN=…) et
PublisherDisplayName. --images : seulement les images du paquet, à partir de assets/icone.png. --pri : la liste des images par taille, faite
une fois par makepri sur un Windows ; sans elle, seules les images sans mention de taille servent."""
import argparse, base64, hashlib, os, re, struct, sys, time, zlib
from urllib.parse import quote
from xml.sax.saxutils import quoteattr

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(ICI))
BLOC = 65536
# Ce que le logiciel ouvre : la même liste que l'installateur.
IMAGES = "png jpg jpeg webp tif tiff psd".split()
LANGUES = ["en-US", "fr-FR", "ru-RU", "ja-JP", "zh-Hans"]
TYPES = {"exe": "application/x-msdownload", "png": "image/png", "xml": "application/vnd.ms-appx.manifest+xml", "txt": "text/plain", "md": "text/markdown",
         "pack": "application/octet-stream", "pri": "application/octet-stream"}
# Déjà serrés : les resserrer ne gagne rien.
TELS = {"png", "pack"}
# Nom dans le manifeste, largeur, hauteur, part du logo.
TUILES = [("Square150x150Logo", 150, 150, .66), ("Wide310x150Logo", 310, 150, .66), ("Square310x310Logo", 310, 310, .6), ("Square71x71Logo", 71, 71, .8),
          ("Square44x44Logo", 44, 44, 1.), ("StoreLogo", 50, 50, 1.), ("Document", 44, 44, 1.)]


def images(dossier):
    """Les images du paquet : à leur taille, puis aux tailles des écrans fins et de la barre des tâches."""
    from PIL import Image
    logo = Image.open(os.path.join(RACINE, "assets", "icone.png")).convert("RGBA")
    logo = logo.crop(logo.getbbox())
    os.makedirs(dossier, exist_ok=True)

    def faire(nom, w, h, part):
        c = max(1, round(min(w, h) * part))
        im, l = Image.new("RGBA", (w, h)), logo.resize((c, c), Image.LANCZOS)
        im.paste(l, ((w - c) // 2, (h - c) // 2))
        im.save(os.path.join(dossier, nom + ".png"), optimize=True)

    for nom, w, h, part in TUILES:
        faire(nom, w, h, part)
        for e in (125, 150, 200, 400):
            faire(f"{nom}.scale-{e}", round(w * e / 100), round(h * e / 100), part)
    for t in (16, 24, 32, 48, 256):
        for suite in ("", "_altform-unplated", "_altform-lightunplated"):
            faire(f"Square44x44Logo.targetsize-{t}{suite}", t, t, 1.)


def manifeste(o):
    a = quoteattr
    types = lambda l: "".join(f"<uap:FileType>.{e}</uap:FileType>" for e in l)
    return f"""<?xml version="1.0" encoding="utf-8"?>
<Package xmlns="http://schemas.microsoft.com/appx/manifest/foundation/windows10" xmlns:uap="http://schemas.microsoft.com/appx/manifest/uap/windows10" xmlns:rescap="http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities" IgnorableNamespaces="uap rescap">
  <Identity Name={a(o.nom)} Publisher={a(o.editeur)} Version="{o.version}.0" ProcessorArchitecture="x64" />
  <Properties>
    <DisplayName>Perfect Crop</DisplayName>
    <PublisherDisplayName>{a(o.affichage)[1:-1]}</PublisherDisplayName>
    <Logo>Assets\\StoreLogo.png</Logo>
  </Properties>
  <Dependencies>
    <TargetDeviceFamily Name="Windows.Desktop" MinVersion="10.0.17763.0" MaxVersionTested="10.0.26100.0" />
  </Dependencies>
  <Resources>
{chr(10).join(f'    <Resource Language="{l}" />' for l in LANGUES)}
  </Resources>
  <Applications>
    <Application Id="PerfectCrop" Executable="perfect-crop.exe" EntryPoint="Windows.FullTrustApplication">
      <uap:VisualElements DisplayName="Perfect Crop" Description="Photo editing and design" BackgroundColor="transparent" Square150x150Logo="Assets\\Square150x150Logo.png" Square44x44Logo="Assets\\Square44x44Logo.png">
        <uap:DefaultTile Wide310x150Logo="Assets\\Wide310x150Logo.png" Square71x71Logo="Assets\\Square71x71Logo.png" Square310x310Logo="Assets\\Square310x310Logo.png" ShortName="Perfect Crop" />
      </uap:VisualElements>
      <Extensions>
        <uap:Extension Category="windows.fileTypeAssociation">
          <uap:FileTypeAssociation Name="perfectcrop">
            <uap:DisplayName>Perfect Crop</uap:DisplayName>
            <uap:Logo>Assets\\Document.png</uap:Logo>
            <uap:SupportedFileTypes>{types(["pcrop"])}</uap:SupportedFileTypes>
          </uap:FileTypeAssociation>
        </uap:Extension>
        <uap:Extension Category="windows.fileTypeAssociation">
          <uap:FileTypeAssociation Name="image">
            <uap:SupportedFileTypes>{types(IMAGES)}</uap:SupportedFileTypes>
          </uap:FileTypeAssociation>
        </uap:Extension>
      </Extensions>
    </Application>
  </Applications>
  <Capabilities>
    <Capability Name="internetClient" />
    <rescap:Capability Name="runFullTrust" />
  </Capabilities>
</Package>
""".encode()


class Paquet:
    """Une archive zip dont chaque bloc de 64 Ko se lit seul, avec son empreinte dans AppxBlockMap.xml."""

    def __init__(self, sortie):
        self.f, self.rangs, self.carte = open(sortie, "wb"), [], []
        t = time.gmtime()
        self.date = ((t.tm_year - 1980) << 9 | t.tm_mon << 5 | t.tm_mday, t.tm_hour << 11 | t.tm_min << 5 | t.tm_sec // 2)

    def ajoute(self, nom, d, carte=True):
        serre = nom.rsplit(".", 1)[-1].lower() not in TELS and len(d) > 0
        # Dans l'archive, un nom s'écrit comme une adresse ; celui des types garde ses crochets.
        n = (nom if nom == "[Content_Types].xml" else quote(nom)).encode()
        out, blocs, z = [], [], zlib.compressobj(9, zlib.DEFLATED, -15)
        for i in range(0, len(d), BLOC):
            b = d[i:i + BLOC]
            c = z.compress(b) + z.flush(zlib.Z_FULL_FLUSH) if serre else b
            out.append(c)
            s = f' Size="{len(c)}"' if serre else ""
            blocs.append(f'<Block Hash="{base64.b64encode(hashlib.sha256(b).digest()).decode()}"{s}/>')
        if serre:
            out.append(z.flush(zlib.Z_FINISH))
        c = b"".join(out)
        assert len(c) < 1 << 32 and self.f.tell() < 1 << 32
        tete = struct.pack("<HHHHHIIIHH", 20, 0, 8 if serre else 0, self.date[1], self.date[0], zlib.crc32(d), len(c), len(d), len(n), 0)
        self.rangs.append((tete, n, self.f.tell()))
        self.f.write(b"PK\3\4" + tete + n + c)
        if carte:
            self.carte.append(f'<File Name={quoteattr(nom.replace("/", chr(92)))} Size="{len(d)}" LfhSize="{30 + len(n)}">{"".join(blocs)}</File>')

    def finit(self):
        entete = '<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n'
        self.ajoute("AppxBlockMap.xml", (entete + '<BlockMap xmlns="http://schemas.microsoft.com/appx/2010/blockmap" HashMethod="http://www.w3.org/2001/04/xmlenc#sha256">'
                                         + "".join(self.carte) + "</BlockMap>").encode(), False)
        ext = sorted({r[1].decode().rsplit(".", 1)[-1].lower() for r in self.rangs})
        self.ajoute("[Content_Types].xml", (entete + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                                            + "".join(f'<Default Extension="{e}" ContentType="{TYPES[e]}"/>' for e in ext)
                                            + '<Override PartName="/AppxBlockMap.xml" ContentType="application/vnd.ms-appx.blockmap+xml"/></Types>').encode(), False)
        debut = self.f.tell()
        for tete, n, ou in self.rangs:
            # Le même entête, avec la version de qui l'a fait devant, puis commentaire, disque, droits et place.
            self.f.write(b"PK\1\2" + struct.pack("<H", 45) + tete + struct.pack("<HHHII", 0, 0, 0, 0, ou) + n)
        long, k = self.f.tell() - debut, len(self.rangs)
        # Windows demande la fin longue, même pour une petite archive.
        fin = self.f.tell()
        self.f.write(b"PK\6\6" + struct.pack("<QHHIIQQQQ", 44, 45, 45, 0, 0, k, k, long, debut))
        self.f.write(b"PK\6\7" + struct.pack("<IQI", 0, fin, 1))
        self.f.write(b"PK\5\6" + struct.pack("<HHHHIIH", 0, 0, k, k, long, debut, 0))
        self.f.close()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("dossier", nargs="?")
    p.add_argument("sortie", nargs="?")
    p.add_argument("--images")
    p.add_argument("--nom", default="PerfectCrop.PerfectCrop")
    p.add_argument("--editeur", default="CN=Perfect Crop")
    p.add_argument("--affichage", default="Perfect Crop")
    p.add_argument("--version")
    p.add_argument("--pri")
    p.add_argument("--tuiles", default=os.path.join(RACINE, "assets", "boutique"))
    o = p.parse_args()
    if o.images:
        return images(o.images)
    if not o.dossier or not o.sortie:
        sys.exit(__doc__)
    if not o.version:
        o.version = re.search(r'^version = "(.*)"', open(os.path.join(RACINE, "Cargo.toml"), encoding="utf-8").read(), re.M)[1]
    if not re.fullmatch(r"[A-Za-z0-9.-]{3,50}", o.nom) or not o.editeur.startswith("CN="):
        sys.exit("Le nom ne prend que des lettres, des chiffres, des points et des tirets ; l'éditeur commence par CN=")
    z = Paquet(o.sortie)
    for base, prefixe in ((o.dossier, ""), (o.tuiles, "Assets/")):
        for r, ds, fs in os.walk(base):
            ds.sort()
            for f in sorted(fs):
                n = prefixe + os.path.relpath(os.path.join(r, f), base).replace(os.sep, "/")
                # Le dossier data ferait une version portable, et le désinstallateur n'a rien à faire ici. Sans liste, une image par taille ne sert pas.
                if n.startswith("data/") or n in ("desinstaller.exe", "README.txt") or prefixe and not o.pri and re.search(r"\.(scale|targetsize)-", n):
                    continue
                z.ajoute(n, open(os.path.join(r, f), "rb").read())
    if o.pri:
        z.ajoute("resources.pri", open(o.pri, "rb").read())
    z.ajoute("AppxManifest.xml", manifeste(o))
    z.finit()
    print(f"{o.sortie} : {len(z.rangs)} fichiers, {os.path.getsize(o.sortie) / 1e6:.1f} Mo, version {o.version}")


main()
