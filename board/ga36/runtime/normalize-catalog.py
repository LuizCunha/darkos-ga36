from pathlib import Path
def game_count(text):
    return (text.replace('%i ITEM DISPONÍVEL', '%i JOGO DISPONÍVEL')
                .replace('%i ITENS DISPONÍVEIS', '%i JOGOS DISPONÍVEIS')
                .replace('msgstr[0] "%i JEU DISPONIBLE"', 'msgstr[0] "%i JOGO DISPONÍVEL"')
                .replace('msgstr[1] "%i JEUX DISPONIBLES"', 'msgstr[1] "%i JOGOS DISPONÍVEIS"'))

def normalize(path):
    lines=Path(path).read_text(encoding="utf-8").splitlines();out=[];skip=False
    for line in lines:
        if skip:
            skip=False
            if line=='msgstr ""':continue
        if line.startswith('msgid ""), false,'):
            skip=True;continue
        if line.startswith('msgid "THE \\') or line.startswith('msgid "O \\'):
            continue
        if line in ['msgid "A,AN,THE"','msgid "EMULATIONSTATION"'] and out and out[-1]==line:
            line=line.replace('msgid ','msgstr ',1)
        if line=='msgstr "IMAGEM DE CARREGAMENTO DO JOGO""':line=line[:-1]
        out.append(line)
    Path(path).write_text(game_count('\n'.join(out)+'\n'),encoding='utf-8')
if __name__=='__main__':
    import sys
    normalize(sys.argv[1])
