"""Ortam genellemesi (OLCUTLER16.md): kendi ürettiğimiz iki Mitsuba/Sionna sahnesinin XML'i (yalnız Mitsuba'nın yerleşik dikdörtgen/küp şekilleri).

A1 : açık alan  = yalnız düz zemin (800 x 800 m, ITU beton), bina yok.
K1 : dar sürekli kanyon = aynı zemin + iki sürekli beton duvar (iç yüzler y = +-9 m, yükseklik 40 m, x in [-300, 300] m).
Yerel eksen mevcut deneyle aynı: x yol boyunca, y yanal, z yukarı; baz istasyonu (-60, 0, 10), araç şeritleri y = +5,6 ve -4,9 (+-0,5).
Çalıştırma: python -X utf8 sahne16.py   (XML'leri cikti/d16/sahne/ altına yazar)
"""
import pathlib

KOK = pathlib.Path(__file__).resolve().parent
KLASOR = KOK / "cikti" / "d16" / "sahne"

BASLIK = """<scene version="2.1.0">
	<bsdf type="itu-radio-material" id="concrete">
		<string name="type" value="concrete"/>
		<float name="thickness" value="0.3"/>
	</bsdf>
	<shape type="rectangle" id="mesh-zemin">
		<transform name="to_world"><scale x="400" y="400" z="1"/></transform>
		<ref id="concrete" name="bsdf"/>
	</shape>
"""
DUVAR = """	<shape type="cube" id="mesh-duvar_{ad}">
		<transform name="to_world"><scale x="300" y="5" z="20"/><translate x="0" y="{y}" z="20"/></transform>
		<ref id="concrete" name="bsdf"/>
	</shape>
"""


def yaz():
    KLASOR.mkdir(parents=True, exist_ok=True)
    (KLASOR / "A1.xml").write_text(BASLIK + "</scene>\n", encoding="utf8")
    (KLASOR / "K1.xml").write_text(BASLIK + DUVAR.format(ad="sol", y=14) + DUVAR.format(ad="sag", y=-14) + "</scene>\n", encoding="utf8")


if __name__ == "__main__":
    yaz()
    import numpy as np
    import sionna.rt as rt

    for ad in ("A1", "K1"):
        s = rt.load_scene(str(KLASOR / f"{ad}.xml"), merge_shapes=True)
        bb = s.mi_scene.bbox()
        print(ad, np.array(bb.min), np.array(bb.max), list(s.objects))
