import sys
import os

FILE = "playlist.m3u"
LOGO = "https://logos-world.net/wp-content/uploads/2025/07/Italian-Serie-A-Symbol-500x281.png"
TEAMS = {"Atalanta", "Bologna", "Cagliari", "Como", "Fiorentina",
        "Frosinone", "Genoa", "Inter", "Juventus", "Lazio",
        "Lecce", "Milan", "Monza", "Napoli", "Parma",
        "Roma", "Sassuolo", "Torino", "Udinese", "Venezia"}

def parsePlaylist(filepath):
    if not os.path.exists(filepath):
        return []

    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    blocks = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith('#EXTINF:'):
            name = line.split(',', 1)[-1].strip()
            i += 1
            while i < len(lines) and not lines[i].strip().startswith('http'):
                i += 1
                if lines[i].find('license_key') != -1:
                    key = lines[i]
            if i < len(lines) and lines[i].strip().startswith('http'):
                blocks.append({
                    'name': name,
                    'mpd': lines[i],
                    'key': key
                })
        else:
            i += 1
    return blocks

def main():
    oldBlocks = parsePlaylist(FILE)
    if not oldBlocks:
        print(f"❌ Il file {FILE} non esiste. Nessun aggiornamento possibile.")
        sys.exit(1)

    events = []

    for block in oldBlocks:        
        target = any(i in block['name'] for i in TEAMS) or block['name'].find('DAZN 1')
        if target != -1:
            events.append('#EXTINF:-1 tvg-logo="'+LOGO+'" group-title="Serie A",'+block['name']+'\n')
            events.append('#KODIPROP:inputstream.adaptive.manifest_type=mpd\n')
            events.append('#KODIPROP:inputstream.adaptive.license_type=clearkey\n')
            events.append(block['key'])
            events.append(block['mpd'])

    with open('events.m3u', 'w', encoding='utf-8') as f:
        f.write("#EXTM3U\n")
        for line in events:
            f.write(line)
    
    if events:
        print(f"{len(events)//5} eventi trovati.")
    else:
        print("Nessun evento trovato!")


if __name__ == "__main__":
    main()
