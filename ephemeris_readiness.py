"""Preflight the sealed calculation inventory before serving requests."""
import libephemeris as ephe
from pathlib import Path
from hashlib import file_digest

# Immutable coefficients required by the admitted legacy calculation range.
REQUIRED_DATA = {
    'medium_core.leb2': (37267685, 'b74970cc37f8d0316c6a6fc0c72a5690d2b1f38f65352590a70ecb6500c9572d'),
    'medium_asteroids.leb2': (6476624, 'f7a3784a1e29a1fcc42ad9736f0333bc690535befea008e86a7b799a4a7652d9'),
}


def preflight():
    ephe.set_precision_tier('medium')
    ephe.set_network_policy('sealed')
    ephe.set_auto_spk_download(False)
    ephe.set_calc_mode('leb')
    directory = Path(ephe.get_leb_dir())
    for name, (size, digest) in REQUIRED_DATA.items():
        path = directory / name
        if not path.is_file() or path.stat().st_size != size:
            raise RuntimeError(f'Missing or invalid coefficient file: {name}')
        with path.open('rb') as stream:
            if file_digest(stream, 'sha256').hexdigest() != digest:
                raise RuntimeError(f'Coefficient integrity check failed: {name}')
    context = ephe.EphemerisContext()
    for year, month, day in ((1800, 1, 1), (2000, 1, 1), (2100, 12, 31)):
        jd = ephe.julday(year, month, day, 12.0)
        for body in (*range(13), 15):
            context.calc_ut(jd, body, ephe.FLG_SWIEPH | ephe.FLG_SPEED)
