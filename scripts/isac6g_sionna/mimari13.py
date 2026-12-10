"""OLCUTLER13.md: iki alternatif mimari (temel ağ: ikinci.ag_kur, ~37,9 bin parametre, alıcı alan 35).

Üçü de aynı girdiyi (genel beyazlatma haritası, log + ortanca çıkarma) alır, tek kanallı logit haritası verir; tüm evrişimler
dairesel dolgulu (temel ağ gibi). Yalnız yapı farklıdır.
  artik : ResNet tarzı, 9 evrişim, BatchNorm yok (temel ağda da yok), 4 artık blok (genişleme 1,2,4,1), 24 kanal.
  unet  : 3 düzeyli kodlayıcı-çözücü (maxpool 2, en yakın komşu 2x yukarı örnekleme, atlama bağlantısı), kanallar 12/24/48.
"""
import torch
import torch.nn as nn


def evr(g, c, k=3, d=1):
    return nn.Conv2d(g, c, k, padding=d * (k // 2), dilation=d, padding_mode="circular")


class ArtikBlok(nn.Module):
    def __init__(self, c, d):
        super().__init__()
        self.a, self.b = evr(c, c, 3, d), evr(c, c, 3, d)

    def forward(self, x):
        return torch.relu(x + self.b(torch.relu(self.a(x))))


class Artik(nn.Module):
    def __init__(self, c=24, genisleme=(1, 2, 4, 1)):
        super().__init__()
        self.giris = nn.Sequential(evr(1, c, 5, 1), nn.ReLU())
        self.bloklar = nn.Sequential(*[ArtikBlok(c, d) for d in genisleme])
        self.bas = nn.Conv2d(c, 1, 1)

    def forward(self, x):
        return self.bas(self.bloklar(self.giris(x)))


def cift(g, c):
    return nn.Sequential(evr(g, c), nn.ReLU(), evr(c, c), nn.ReLU())


class UNet(nn.Module):
    def __init__(self, c=(12, 24, 48)):
        super().__init__()
        c1, c2, c3 = c
        self.e1, self.e2, self.e3 = cift(1, c1), cift(c1, c2), cift(c2, c3)
        self.d2, self.d1 = cift(c3 + c2, c2), cift(c2 + c1, c1)
        self.bas = nn.Conv2d(c1, 1, 1)
        self.asagi = nn.MaxPool2d(2)
        self.yukari = nn.Upsample(scale_factor=2, mode="nearest")

    def forward(self, x):
        a1 = self.e1(x)
        a2 = self.e2(self.asagi(a1))
        a3 = self.e3(self.asagi(a2))
        b2 = self.d2(torch.cat([self.yukari(a3), a2], 1))
        b1 = self.d1(torch.cat([self.yukari(b2), a1], 1))
        return self.bas(b1)


def temel_ag():
    import importlib.util
    import pathlib

    yol = pathlib.Path(__file__).resolve().parents[1] / "isac6g_yz"
    import sys
    if str(yol) not in sys.path:
        sys.path.insert(0, str(yol))
    import ikinci
    return ikinci.ag_kur()


def kur(ad):
    return {"artik": Artik, "unet": UNet, "temel": temel_ag}[ad]()


def parametre(m):
    return sum(p.numel() for p in m.parameters())


def alici_alan(m, boy=(1, 1, 128, 64)):
    """Orta pikselin çıktısının girdideki gradyan ayak izi (satır, sütun uzunluğu): ReLU'lar ağırlıklara bağlı olduğundan
    rastgele girdide ölçülen ampirik üst sınırdır."""
    x = torch.randn(*boy, requires_grad=True)
    y = m(x)
    y[0, 0, boy[2] // 2, boy[3] // 2].backward()
    g = (x.grad[0, 0] != 0)
    r, s = g.any(1).sum().item(), g.any(0).sum().item()
    return r, s


if __name__ == "__main__":
    torch.manual_seed(0)
    for ad in ("temel", "artik", "unet"):
        m = kur(ad)
        print(ad, parametre(m), alici_alan(m), tuple(m(torch.zeros(2, 1, 256, 64)).shape))
