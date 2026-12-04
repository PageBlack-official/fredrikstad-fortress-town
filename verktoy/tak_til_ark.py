#!/usr/bin/env python3
"""Takformen og mønet fra høydemodellen inn i husarket (PAG-1738 22.11, CEO-juryen på HUS 7 og HUS 10: «DTM og skråfoto skal
prøves for høyde, tak og gavler før noe føres som ukjent»; «les formen av DOM først»).

Kilde: kilder/husregister/tak_dom.json (verktoy/tak_dom.py: Kartverkets DOM 1 m − DTM 1 m, CC BY 4.0). Skråfoto er ikke hentet
(Norge i bilder krever lisens). Skriver bare data i kilder/husark/<id>.json:
  hus.mone              mønet over bakken fra DOM (p90 langs mønet; sammensatt omriss: p90 over hele omrisset)
  hus.takform           {form, ender: [{xy, form}, …], gavl_til?} når DOM kan lese endene (ett rektangulært tak)
  felt_kilder.mone / .takform_dom   kilden og hvordan det er lest
  tak_dom               målingen slik den står i tak_dom.json (status, form, ender, endefall, mone, takfot)
Regelen for formen (dokumentet vinner på konstruksjon, DOM er kontrollen):
  * DOM skiller gavl fra ikke-gavl sikkert, men ikke halvvalm fra helvalm. En ende med gavl er gavl. En ende uten gavl får
    dokumentets form (SEFRAK/RA: valm eller halvvalm); uten dokument DOM-ordet.
  * Dokumentet sier valm/halvvalm, og DOM viser gavl i begge ender: motsagt, ingen takform, skrives i ikke_uttrykt.
  * Dokumentet sier saltak (eller mansard), og DOM viser gavl i begge ender: saltak. Knekken i et mansardtak kan ikke ses i 1 m-
    rutene (tak_dom.py), så den står i ikke_uttrykt.
  * Dokumentet sier saltak, og DOM viser en ende uten gavl: motsagt, ingen takform. Det samme når dokumentet sier pult eller
    flatt, og DOM viser et møne.
  Dokumentet er felt.takform i arket, ellers formen i felt_kilder.takform (teksten før «Modellen»), ellers SEFRAK når
  bygningsnummeret har én post.
  * gavl_til (halvvalm): takfot + (0,75 − endefall) · (møne − takfot), fra samme profil (halvvalmen starter der profilet
    begynner å falle; med samme helning som taket når profilet 75 % av høyden 0,75 − f halve bredder inn).
  * Fløyer og sammensatte omriss: formen leses ikke (bare mønet), og huset står ukjent på formen.
Arkene endres ikke på godkjent-feltet.

    python3 verktoy/tak_til_ark.py <id> …        skriver arkene
    python3 verktoy/tak_til_ark.py -n <id> …     viser hva som ville blitt skrevet"""
import glob, json, os, sys

ROT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROT)
import datalag  # noqa: E402

DATO = '2026-11-22'
KILDE = 'Kartverket DOM 1 m − DTM 1 m (CC BY 4.0), verktoy/tak_dom.py 22.11 (kilder/husregister/tak_dom.json)'


def sefrak_form():
    f = sorted(glob.glob(os.path.join(ROT, 'kilder', 'arkiv', 'sefrak-gamlebyen-*.json')))
    if not f:
        return {}
    ut = {}
    for x in json.load(open(f[-1]))['features']:
        p = x['properties']
        if p.get('bygningsnummer') and p.get('takform'):
            ut.setdefault(f"bnr-{p['bygningsnummer']}", set()).add(p['takform'])
    return ut


def dok_form(a, SF):
    T = (a.get('felt') or {}).get('takform') or {}
    if T.get('verdi'):
        return datalag.takform_ord(T['verdi']), T.get('kilde', '')[:160]
    import re
    t = re.split(r'[Mm]odellen', str((a.get('felt_kilder') or {}).get('takform') or ''))[0]
    if datalag.takform_ord(t):
        return datalag.takform_ord(t), f'husarket: {t[:150]}'
    f = SF.get(a['id']) or set()
    if len(f) == 1:
        t = next(iter(f)); return datalag.takform_ord(t), f'SEFRAK (bygningsnummeret): «{t}»'
    return None, (f'SEFRAK har flere poster på bygningsnummeret: {sorted(f)}' if f else '')


def les(a, d, SF):
    """(hus-endringer, felt_kilder-endringer, ikke_uttrykt-tillegg, kort tekst)"""
    hus, fk, iu = {}, {}, []
    dok, dok_k = dok_form(a, SF)
    if d.get('mone') is not None:
        hus['mone'] = d['mone']
        hvordan = d.get('hoyde_merknad') or 'p90 av profilet langs mønet, midtre halvdel'
        fk['mone'] = f"{KILDE}: {d['mone']} m over bakken ({hvordan}); takfot i DOM {d.get('takfot')} m" + (
            f"; arket hadde {a['hus'].get('mone')} m" if a['hus'].get('mone') not in (None, d['mone']) else '')
    if d.get('status') != 'målt' or d.get('floyer'):
        grunn = d.get('grunn') or 'fløyene måles hver for seg, og endene mot den andre fløyen leses som gavl'
        fk['takform_dom'] = f"{KILDE}: formen er ikke lest ({grunn}). Dokumentet: {dok or 'ingen form'} {('(' + dok_k + ')') if dok_k else ''}"
        iu.append(dict(hva='takformen målt', hvorfor=f'høydemodellen kan ikke lese endene ({grunn}); skråfoto er ikke hentet. '
                       'Formen er ukjent og tegnes nøkternt etter dokumentet (datalag.tak_etter_kilde)'))
        return hus, fk, iu, f"form ikke lest ({grunn[:60]}); møne {d.get('mone')}"
    ender = d['ender']; gavl = [e == 'gavl' for e in ender]
    tekst_dom = f"DOM: {d['form']} (endefall {d['endefall']}; under 0,20 = gavl)"
    if all(gavl):
        if dok in ('valm', 'halvvalm', 'pyramide'):
            fk['takform_dom'] = f"{KILDE}: {tekst_dom}. Motsier dokumentet ({dok}: {dok_k})"
            iu.append(dict(hva='takformen', hvorfor=f'dokumentet sier {dok}, men høydemodellen viser gavl i begge ender. '
                           'Motsagt: ingen hus.takform, huset står rødt til en kilde avgjør'))
            return hus, fk, iu, f'MOTSAGT: {dok} mot gavl/gavl'
        form = 'sal'
        hus['takform'] = dict(form='sal')
        if dok == 'mansard':
            iu.append(dict(hva='knekken i mansardtaket', hvorfor=f'dokumentet sier mansard ({dok_k}); høydemodellen viser gavl i begge '
                           'ender, men 1 m-rutene skiller ikke knekktak fra saltak. Tegnes som saltak med målt møne'))
        fk['takform_dom'] = f"{KILDE}: {tekst_dom}. Dokumentet: {dok or 'ingen'} {('(' + dok_k + ')') if dok_k else ''}"
        return hus, fk, iu, f"saltak (gavl/gavl){' [mansard ikke uttrykt]' if dok == 'mansard' else ''}"
    if dok in ('pult', 'flatt'):
        fk['takform_dom'] = f"{KILDE}: {tekst_dom}, møne − takfot {round(d['mone'] - d['takfot'], 1)} m. Motsier dokumentet ({dok}: {dok_k})"
        iu.append(dict(hva='takformen', hvorfor=f'dokumentet sier {dok}, men høydemodellen viser et møne med fall mot endene. '
                       'Motsagt: ingen hus.takform, huset står rødt til en kilde avgjør (SEFRAK-posten kan gjelde et annet bygg)'))
        return hus, fk, iu, f'MOTSAGT: {dok} mot {d["form"]}'
    if dok == 'sal':
        fk['takform_dom'] = f"{KILDE}: {tekst_dom}. Motsier dokumentet (saltak: {dok_k})"
        iu.append(dict(hva='takformen', hvorfor='dokumentet sier saltak, men høydemodellen viser en ende uten gavl. Motsagt: ingen '
                       'hus.takform, huset står rødt til en kilde avgjør'))
        return hus, fk, iu, 'MOTSAGT: saltak mot ' + d['form']
    if d['form'] == 'pyramide':
        fk['takform_dom'] = f"{KILDE}: {tekst_dom}. Dokumentet: {dok or 'ingen'}"
        iu.append(dict(hva='pyramidetaket', hvorfor='husarket har ingen pyramideform ennå; tegnes etter dokumentet (tak_etter_kilde)'))
        return hus, fk, iu, 'pyramide (ikke i arkformatet)'
    fri = dok if dok in ('valm', 'halvvalm') else None
    eform = ['sal' if g else (fri or ('halvvalm' if e == 'halvvalm' else 'valm')) for g, e in zip(gavl, ender)]
    hoved = next(f for f in eform if f != 'sal')
    T = dict(form=hoved, ender=[dict(xy=xy, form=f) for xy, f in zip(d['ende_xy'], eform)])
    halv = [r for r, f in zip(d['endefall'], eform) if f == 'halvvalm']
    if halv and d.get('takfot') is not None:
        fr = max(0.05, 0.75 - sum(halv) / len(halv))
        T['gavl_til'] = round(a['hus'].get('takfot', d['takfot']) + fr * (d['mone'] - a['hus'].get('takfot', d['takfot'])), 2)
    hus['takform'] = T
    fk['takform_dom'] = (f"{KILDE}: {tekst_dom}. Endene uten gavl har dokumentets form ({dok}: {dok_k})" if fri else
                         f"{KILDE}: {tekst_dom}. Dokumentet skiller ikke ({dok or 'ingen'}); halvvalm/helvalm etter DOM, som ikke er sikkert")
    if not fri:
        iu.append(dict(hva='halvvalm eller helvalm', hvorfor='høydemodellen skiller ikke sikkert, og dokumentet sier ikke'))
    return hus, fk, iu, f"{hoved}: ender {eform}" + (f", gavl_til {T.get('gavl_til')}" if T.get('gavl_til') else '')


def main(ider, tørt=False):
    TD = json.load(open(os.path.join(ROT, 'kilder', 'husregister', 'tak_dom.json')))['hus']
    SF = sefrak_form()
    for id_ in ider:
        sti = os.path.join(ROT, 'kilder', 'husark', f'{id_}.json')
        a = json.load(open(sti, encoding='utf8'))
        d = TD.get(id_)
        if not d:
            print(id_, 'ikke i tak_dom.json'); continue
        hus, fk, iu, kort = les(a, d, SF)
        print(f"{id_:15} {a.get('navn', '')[:34]:34} {kort}")
        if tørt:
            continue
        a.setdefault('hus', {}).update(hus)
        a.setdefault('felt_kilder', {}).update(fk)
        a['tak_dom'] = {k: d.get(k) for k in ('status', 'grunn', 'form', 'ender', 'endefall', 'mone', 'takfot', 'ende_xy') if d.get(k) is not None}
        a['tak_dom'].update(kilde=KILDE, dato=DATO)
        gml = [i for i in a.get('ikke_uttrykt', []) if not any(i.get('hva') == n['hva'] for n in iu)]
        a['ikke_uttrykt'] = gml + iu
        json.dump(a, open(sti, 'w', encoding='utf8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    args = sys.argv[1:]
    tørt = '-n' in args
    main([x for x in args if x != '-n'], tørt)
