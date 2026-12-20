from pathlib import Path
Path('Cross-sport.html').write_text(Path('template').read_text().replace('INSERT',Path('results.json').read_text()))
