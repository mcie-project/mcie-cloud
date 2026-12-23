# -*- coding: utf-8 -*-
"""mcie-cloud : tests automatiques (python3 tests/test_app.py). Base temporaire, rien n'est modifié sur la machine."""
import http.client
import json
import os
import sys
import tempfile
import threading
import unittest
from pathlib import Path

TMP = tempfile.mkdtemp(prefix="mcie-test-")
os.environ["MCIE_DATA"], os.environ["MCIE_CONF"] = TMP + "/data", TMP + "/app.json"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "mcie-cloud"))
from mcsocle import core, server  # noqa: E402
from mcsocle.chargement import charger  # noqa: E402

MDP = "Un-Bon-Secret-2026"


class Client:
    def __init__(self, login=None, mdp=MDP):
        self.cookie, self.jeton = "", ""
        if login:
            c, r = self("POST", "/api/connexion", dict(login=login, mdp=mdp))
            assert c == 200 and r.get("ok"), (c, r)
            self.moi = self("GET", "/api/moi")[1]
            self.jeton = self.moi["csrf"]

    def __call__(self, m, chemin, corps=None, entetes=None, brut=False):
        cx = http.client.HTTPConnection("127.0.0.1", PORT, timeout=20)
        h = {"Content-Type": "application/json", "Cookie": self.cookie, "X-MCIE-Jeton": self.jeton}
        h.update(entetes or {})
        cx.request(m, chemin, corps if isinstance(corps, (bytes, type(None))) else json.dumps(corps), h)
        r = cx.getresponse()
        d = r.read()
        if r.getheader("Set-Cookie"):
            self.cookie = r.getheader("Set-Cookie").split(";")[0]
        self.entetes = r.headers
        cx.close()
        return r.status, d if brut else json.loads(d or b"null")

    def ok(self, *a, **k):
        c, r = self(*a, **k)
        assert c == 200, (a[:2], c, r)
        return r


def setUpModule():
    global PORT, A, SRV
    charger()
    core.initialiser()
    core.inserer("utilisateur", dict(login="admin", nom="Admin", profil="admin", actif=1, source="local", mdp_hash=core.hacher(MDP), mail="admin@test.example"))
    SRV = server.Serveur(("127.0.0.1", 0), server.Gestion)
    PORT = SRV.server_address[1]
    threading.Thread(target=SRV.serve_forever, daemon=True).start()
    A = Client("admin")
    for l, p in COMPTES:
        A.ok("POST", "/api/o/utilisateur", dict(login=l, nom=l.title(), profil=p, mdp=MDP, mail=l + "@test.example", actif=1))
    globals().update({l: Client(l) for l, _ in COMPTES})
    ID.update({r["login"]: r["id"] for r in core.tous("SELECT id,login FROM utilisateur")})


def tearDownModule():
    SRV.shutdown()


ID = {}


class Commun(unittest.TestCase):
    def test_anonyme(self):
        for u in ("/api/moi", "/api/o/utilisateur", "/api/param", "/api/document/1", "/api/admin/journal", "/api/notifs"):
            self.assertEqual(Client()("GET", u)[0], 401)

    def test_csrf(self):
        x = Client("admin")
        x.jeton = "faux"
        self.assertEqual(x("POST", "/api/notifs", {})[0], 403)

    def test_blocage(self):
        A.ok("POST", "/api/o/utilisateur", dict(login="bloque", nom="B", profil=COMPTES[-1][1], mdp=MDP))
        self.assertEqual([Client()("POST", "/api/connexion", dict(login="bloque", mdp="non"))[0] for _ in range(9)], [401] * 8 + [429])
        server.ECHECS.clear()

    def test_reserve_admin(self):
        u = globals()[COMPTES[-1][0]]
        for a in ("/api/param", "/api/admin/etat", "/api/admin/journal", "/api/admin/jetons", "/api/sauvegarde/x"):
            self.assertEqual(u("GET", a)[0], 403, a)
        self.assertEqual(u("PUT", "/api/o/utilisateur/%d" % ID[COMPTES[-1][0]], dict(profil="admin"))[0], 403)
        self.assertEqual(u("PUT", "/api/param", dict(organisation="x"))[0], 403)

    def test_dernier_admin(self):
        self.assertEqual(A("PUT", "/api/o/utilisateur/%d" % ID["admin"], dict(actif=0))[0], 400)

    def test_secrets(self):
        A.ok("PUT", "/api/param", dict(smtp_mdp="motsecret", smtp_hote="mail.test"))
        self.assertNotIn("motsecret", json.dumps(A.ok("GET", "/api/param")))
        self.assertNotIn("pbkdf2", json.dumps(A.ok("GET", "/api/o/utilisateur/%d" % ID["admin"])))
        A.ok("PUT", "/api/param", dict(smtp_hote="autre.test"))
        self.assertEqual(core.param("smtp_mdp"), "")

    def test_traversee(self):
        for u in ("/../mcsocle/core.py", "/%2e%2e/mcsocle/core.py", "/x/../../etc/passwd"):
            self.assertEqual(A("GET", u, brut=True)[0], 404)

    def test_listes(self):
        for k in A.moi["objets"]:
            for s in ("?q=a+b&tri=nom", "/csv", "?tri=x;--&f_nom='"):
                self.assertEqual(A("GET", "/api/o/%s%s" % (k, s), brut=True)[0], 200, k + s)
            self.assertEqual(A("GET", "/api/choix/" + k)[0], 200, k)
        for u in ("/api/admin/etat", "/api/admin/journal", "/api/admin/courriels", "/api/admin/jetons", "/api/recherche?q=a", "/api/compteurs"):
            self.assertEqual(A("GET", u)[0], 200, u)

    def test_sauvegarde(self):
        g = A.ok("POST", "/api/o/groupe", dict(nom="Avant"))["id"]
        n = core.sauvegarder()
        core.executer("UPDATE groupe SET nom='Après' WHERE id=?", g)
        core.restaurer(core.SAUV / n)
        self.assertEqual(core.val("SELECT nom FROM groupe WHERE id=?", g), "Avant")


import base64
import re
import subprocess
import time
import urllib.parse
import zipfile
import io
import datetime as dt

from appli import dav, fichiers as F, organiseur as O

COMPTES = [("ana", "utilisateur"), ("bob", "utilisateur"), ("eva", "utilisateur")]


def envoyer(cl, nom, contenu, parent=None, base="/api/envoi", plus="", **k):
    e = cl.ok("POST", base + ("?" + plus if plus else ""), dict(nom=nom, taille=len(contenu), parent=parent, **k))
    c, r = cl("PUT", "%s/%s?pos=0&%s" % (base, e["jeton"], plus), contenu)
    assert c == 200 and r["fini"], (c, r)
    return r["id"]


def lister(cl, d=None, **k):
    return cl.ok("GET", "/api/fichiers?" + urllib.parse.urlencode(dict(k, **({"dossier": d} if d else {}))))["fichiers"]


def agir(cl, a, ids=(), **k):
    return cl("POST", "/api/fichiers", dict(k, action=a, ids=list(ids)))


class Fichiers(unittest.TestCase):
    def dossier(self, cl, nom, parent=None):
        c, r = agir(cl, "dossier", nom=nom, parent=parent)
        assert c == 200, r
        return r["id"]

    def test_envoi_reprise_versions(self):
        d = self.dossier(ana, "Envois")
        c = os.urandom(300000)
        e = ana.ok("POST", "/api/envoi", dict(nom="gros.bin", taille=len(c), parent=d))["jeton"]
        self.assertEqual(ana("PUT", "/api/envoi/%s?pos=0" % e, c[:100000]), (200, dict(pos=100000)))
        self.assertEqual(ana("PUT", "/api/envoi/%s?pos=0" % e, c[:100000])[0], 409)
        self.assertEqual(ana("PUT", "/api/envoi/%s?pos=0" % e, b"")[1]["pos"], 100000)
        self.assertEqual(bob("PUT", "/api/envoi/%s?pos=100000" % e, c[100000:])[0], 404)
        i = ana.ok("PUT", "/api/envoi/%s?pos=100000" % e, c[100000:])["id"]
        self.assertEqual(ana("GET", "/api/contenu/%d" % i, brut=True), (200, c))
        self.assertEqual(ana("GET", "/api/contenu/%d" % i, entetes={"Range": "bytes=10-19"}, brut=True), (206, c[10:20]))
        self.assertEqual(envoyer(ana, "GROS.bin", b"v2", d), i)           # même nom : nouvelle version
        v = ana.ok("GET", "/api/fichiers/%d" % i)["versions"]
        self.assertEqual(ana("GET", "/api/contenu/%d?version=%d" % (i, v[0]["id"]), brut=True)[1], c)
        self.assertEqual(agir(ana, "version_restaurer", [i], version=v[0]["id"])[0], 200)
        self.assertEqual(ana("GET", "/api/contenu/%d" % i, brut=True)[1], c)
        self.assertEqual(F.verifier(), (0, 0))

    def test_noms(self):
        for n in ("..", "a/b", "", "x\x00y", " . "):
            self.assertEqual(agir(ana, "dossier", nom=n)[0], 400, n)
        d = self.dossier(ana, "Unique")
        self.assertEqual(agir(ana, "dossier", nom="UNIQUE")[0], 409)
        i = envoyer(ana, "C:\\Users\\x\\é.txt", b"a", d)
        self.assertEqual(ana.ok("GET", "/api/fichiers/%d" % i)["nom"], "é.txt")
        envoyer(ana, "p.jpg", b"x", d, dossier="photos/2026")
        self.assertEqual([x["nom"] for x in lister(ana, d)], ["photos", "é.txt"])

    def test_droits_et_partages(self):
        d = self.dossier(ana, "Privé")
        s = self.dossier(ana, "Sous", d)
        i = envoyer(ana, "a.txt", b"secret", s)
        for u in ("/api/fichiers/%d" % i, "/api/contenu/%d" % i, "/api/texte/%d" % i, "/api/fichiers?dossier=%d" % s, "/api/miniature/%d" % i, "/api/zip?ids=%d" % i):
            self.assertEqual(bob("GET", u, brut=True)[0], 404, u)
        for a in ("renommer", "supprimer", "copier", "commenter", "effacer"):
            self.assertEqual(agir(bob, a, [i], nom="x", texte="x")[0], 404, a)
        self.assertEqual(bob("POST", "/api/partage/%d" % i, dict(utilisateur_id=ID["bob"]))[0], 404)
        ana.ok("POST", "/api/partage/%d" % d, dict(utilisateur_id=ID["bob"], droits="lecture"))
        self.assertEqual(bob("GET", "/api/contenu/%d" % i, brut=True)[1], b"secret")
        self.assertIn(d, [x["id"] for x in lister(bob, vue="recus")])
        self.assertEqual(agir(bob, "renommer", [i], nom="x")[0], 403)
        self.assertEqual(bob("POST", "/api/envoi", dict(nom="b", taille=1, parent=s))[0], 403)
        self.assertEqual(bob("PUT", "/api/texte/%d" % i, dict(texte="x"))[0], 403)
        ana.ok("POST", "/api/partage/%d" % d, dict(utilisateur_id=ID["bob"], droits="ecriture"))
        k = envoyer(bob, "b.txt", b"de bob", s)
        self.assertEqual(ana.ok("GET", "/api/fichiers/%d" % k)["proprietaire"], "Ana")       # l'espace utilisé est celui du propriétaire du dossier
        self.assertEqual(agir(bob, "supprimer", [d])[0], 403)
        self.assertEqual(bob("POST", "/api/partage/%d" % d, dict(utilisateur_id=ID["eva"]))[0], 403)
        self.assertEqual(agir(bob, "supprimer", [k])[0], 200)
        self.assertEqual(agir(bob, "deplacer", [s])[0], 200)                                     # sortie du partage : Bob en devient propriétaire
        self.assertEqual(core.val("SELECT proprietaire_id FROM noeud WHERE id=?", i), ID["bob"])
        p = ana.ok("GET", "/api/fichiers/%d" % d)["partages"][0]["id"]
        ana.ok("POST", "/api/partage/%d" % d, dict(retirer=p))
        self.assertEqual(bob("GET", "/api/fichiers/%d" % d)[0], 404)

    def test_deplacer_copier_corbeille(self):
        a, b = self.dossier(ana, "A1"), self.dossier(ana, "B1")
        i = envoyer(ana, "f.txt", b"abc", a)
        self.assertEqual(agir(ana, "deplacer", [a], vers=a)[0], 400)
        c = self.dossier(ana, "dedans", a)
        self.assertEqual(agir(ana, "copier", [a], vers=c)[0], 400)
        self.assertEqual(agir(ana, "copier", [a], vers=b)[0], 200)
        k = lister(ana, lister(ana, b)[0]["id"])
        self.assertEqual([x["nom"] for x in k], ["dedans", "f.txt"])
        envoyer(ana, "f.txt", b"nouveau", a)
        self.assertEqual(ana("GET", "/api/contenu/%d" % k[1]["id"], brut=True)[1], b"abc")   # la copie est indépendante
        self.assertEqual(agir(ana, "supprimer", [a])[0], 200)
        self.assertEqual(ana("GET", "/api/fichiers?dossier=%d" % a)[0], 404)
        self.assertEqual(agir(ana, "restaurer", [a])[0], 200)
        self.assertEqual(ana("GET", "/api/contenu/%d" % i, brut=True)[1], b"nouveau")
        agir(ana, "supprimer", [a])
        self.assertEqual(agir(ana, "effacer", [b])[0], 400)
        self.assertEqual(agir(ana, "effacer", [a])[0], 200)
        self.assertEqual(ana("GET", "/api/contenu/%d" % i, brut=True)[0], 404)
        self.assertEqual(F.verifier(), (0, 0))

    def test_quota(self):
        A.ok("PUT", "/api/o/utilisateur/%d" % ID["eva"], dict(quota_go=1))
        self.assertEqual(eva("POST", "/api/envoi", dict(nom="x", taille=2 * 1073741824))[0], 507)
        i = envoyer(eva, "x", b"1" * 1000)
        self.assertEqual(eva.ok("GET", "/api/espace"), dict(utilise=1000, quota=1073741824))
        agir(eva, "supprimer", [i])
        agir(eva, "vider")
        self.assertEqual(eva.ok("GET", "/api/espace")["utilise"], 0)

    def test_texte(self):
        i = agir(ana, "texte", nom="Note")[1]["id"]
        t = ana.ok("GET", "/api/texte/%d" % i)
        e = ana.ok("PUT", "/api/texte/%d" % i, dict(texte="un", etag=t["etag"]))["etag"]
        self.assertEqual(ana("PUT", "/api/texte/%d" % i, dict(texte="deux", etag=t["etag"]))[0], 409)
        ana.ok("PUT", "/api/texte/%d" % i, dict(texte="deux", etag=e))
        self.assertEqual(ana.ok("GET", "/api/texte/%d" % i)["texte"], "deux")
        k = envoyer(ana, "bin.txt", bytes(range(256)))
        self.assertEqual(ana("GET", "/api/texte/%d" % k)[0], 400)

    def test_contenu_actif_jamais_affiche(self):
        for n in ("x.html", "x.svg"):
            i = envoyer(ana, n, b"<svg xmlns='http://www.w3.org/2000/svg' onload='alert(1)'/>")
            ana("GET", "/api/contenu/%d?voir=1" % i, brut=True)
            self.assertIn("attachment", ana.entetes["Content-Disposition"])
            self.assertEqual(ana.entetes["Content-Type"], "application/octet-stream")

    def test_miniature(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow absent (paquet python3-pil, installé par install.sh)")
        b = io.BytesIO()
        Image.new("RGB", (900, 600), (9, 99, 200)).save(b, "PNG")
        i = envoyer(ana, "i.png", b.getvalue())
        self.assertEqual(Image.open(io.BytesIO(ana("GET", "/api/miniature/%d" % i, brut=True)[1])).size, (320, 213))
        self.assertEqual(ana("GET", "/api/miniature/%d" % envoyer(ana, "faux.png", b"rien"))[0], 404)

    def test_zip(self):
        d = self.dossier(ana, "Zip é")
        envoyer(ana, "a.txt", b"1", d)
        self.dossier(ana, "vide", d)
        z = zipfile.ZipFile(io.BytesIO(ana("GET", "/api/zip?ids=%d" % d, brut=True)[1]))
        self.assertIsNone(z.testzip())
        self.assertEqual(sorted(z.namelist()), ["Zip é/", "Zip é/a.txt", "Zip é/vide/"])

    def test_liens(self):
        d, dehors = self.dossier(ana, "Public"), envoyer(ana, "dehors.txt", b"non")
        i = envoyer(ana, "in.txt", b"oui", d)
        l = ana.ok("POST", "/api/partage/%d" % d, dict(type="lien", mdp="motdepasse"))
        g, u = Client(), "/api/lien/" + l["jeton"]
        r = g.ok("GET", u)
        self.assertTrue(r["mdp"])
        self.assertNotIn("nom", r)
        self.assertEqual(g("GET", "%s/%d" % (u, i))[0], 401)
        self.assertEqual(g("POST", u, dict(mdp="non"))[0], 403)
        a = "?a=" + g.ok("POST", u, dict(mdp="motdepasse"))["a"]
        self.assertEqual([f["nom"] for f in g.ok("GET", u + a)["fichiers"]], ["in.txt"])
        self.assertEqual(g("GET", "%s/%d%s" % (u, i, a), brut=True), (200, b"oui"))
        self.assertEqual(g("GET", "%s/%d%s" % (u, dehors, a))[0], 404)
        self.assertEqual(g("POST", u + "/envoi" + a, dict(nom="x", taille=1))[0], 403)
        ana.ok("POST", "/api/partage/%d" % d, dict(type="lien", id=l["id"], expire="2020-01-01"))
        self.assertEqual(g("GET", u)[0], 404)
        # dépôt seul : l'invité ne voit rien et ne remplace rien
        l = ana.ok("POST", "/api/partage/%d" % d, dict(type="lien", droits="depot"))
        u = "/api/lien/" + l["jeton"]
        self.assertNotIn("fichiers", g.ok("GET", u))
        self.assertEqual(g("GET", "%s/%d" % (u, i))[0], 403)
        envoyer(g, "in.txt", b"invite", base=u + "/envoi", plus="nom=Marc")
        self.assertEqual(sorted(x["nom"] for x in lister(ana, d)), ["in (2).txt", "in.txt"])
        self.assertTrue(any("Marc" in n["texte"] for n in ana.ok("GET", "/api/notifs")))
        agir(ana, "supprimer", [d])
        self.assertEqual(g("GET", u)[0], 404)
        server.ECHECS.clear()

    def test_menage(self):
        i = envoyer(ana, "vieux.txt", b"0")
        for k in range(1, 6):
            envoyer(ana, "vieux.txt", b"%d" % k)
        core.regler(dict(versions_max=2))
        F.menage()
        self.assertEqual(len(ana.ok("GET", "/api/fichiers/%d" % i)["versions"]), 2)
        agir(ana, "supprimer", [i])
        core.modifier("noeud", i, dict(corbeille="2001-01-01 00:00:00"))
        F.menage()
        self.assertIsNone(core.un("SELECT * FROM noeud WHERE id=?", i))
        self.assertEqual(F.verifier(), (0, 0))
        core.regler(dict(versions_max=20))


class Dav(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = {l: globals()[l].ok("POST", "/api/appmdp", dict(nom="PC"))["mdp"] for l in ("ana", "bob")}

    def d(self, m, ch, corps=None, qui="ana", mdp=None, **e):
        h = {"Authorization": "Basic " + base64.b64encode(("%s:%s" % (qui, mdp or self.m[qui])).encode()).decode(), "Host": "127.0.0.1:%d" % PORT}
        h.update({k.replace("_", "-"): v for k, v in e.items()})
        c = Client()
        r = c(m, "/dav" + urllib.parse.quote(ch), corps, h, brut=True)
        self.h = c.entetes
        return r

    def test_acces(self):
        self.assertEqual(Client()("PROPFIND", "/dav/", brut=True)[0], 401)
        self.assertEqual(self.d("PROPFIND", "/", mdp=MDP)[0], 401)                 # le mot de passe du compte ne suffit pas
        self.assertEqual(Client()("OPTIONS", "/dav/", brut=True)[0], 200)
        self.assertEqual(Client()("OPTIONS", "/", brut=True)[0], 200)
        self.assertEqual(Client()("GET", "/", brut=True)[0], 200)
        server.ECHECS.clear()

    def test_cycle(self):
        self.assertEqual(self.d("MKCOL", "/Réseau été")[0], 201)
        self.assertEqual(self.d("MKCOL", "/Réseau été")[0], 405)
        self.assertEqual(self.d("MKCOL", "/non/x")[0], 409)
        self.assertEqual(self.d("PUT", "/Réseau été/a b.txt", b"un")[0], 201)
        self.assertEqual(self.d("PUT", "/Réseau été/a b.txt", b"deux")[0], 204)
        self.assertEqual(self.d("GET", "/Réseau été/a b.txt"), (200, b"deux"))
        c, x = self.d("PROPFIND", "/Réseau été", Depth="1")
        import xml.etree.ElementTree as ET
        r = [e.text for e in ET.fromstring(x).iter("{DAV:}href")]
        self.assertEqual([urllib.parse.unquote(z) for z in r], ["/dav/Réseau été/", "/dav/Réseau été/a b.txt"])
        dest = lambda p: "http://127.0.0.1:%d/dav%s" % (PORT, urllib.parse.quote(p))
        self.assertEqual(self.d("COPY", "/Réseau été/a b.txt", Destination=dest("/copie.txt"))[0], 201)
        self.assertEqual(self.d("MOVE", "/Réseau été/a b.txt", Destination=dest("/copie.txt"), Overwrite="F")[0], 412)
        self.assertEqual(self.d("MOVE", "/Réseau été/a b.txt", Destination=dest("/copie.txt"))[0], 204)
        self.assertEqual(self.d("GET", "/Réseau été/a b.txt")[0], 404)
        self.assertEqual(self.d("MOVE", "/copie.txt", Destination="http://ailleurs/dav/x")[0], 502)
        self.assertEqual(self.d("DELETE", "/copie.txt")[0], 204)
        self.assertEqual(self.d("PROPPATCH", "/Réseau été", b'<propertyupdate xmlns="DAV:"><set><prop><Win32X xmlns="urn:s:"/></prop></set></propertyupdate>')[0], 207)
        self.assertEqual(self.d("PROPPATCH", "/Réseau été", b'<!DOCTYPE x [<!ENTITY a "b">]><x/>')[0], 400)

    def test_chunked(self):
        import socket
        s = socket.create_connection(("127.0.0.1", PORT))
        s.sendall(("PUT /dav/mac.txt HTTP/1.1\r\nHost: x\r\nTransfer-Encoding: chunked\r\nAuthorization: Basic %s\r\n\r\n4\r\nabcd\r\n3\r\nefg\r\n0\r\n\r\n" % base64.b64encode(("ana:" + self.m["ana"]).encode()).decode()).encode())
        self.assertIn(b" 201 ", s.recv(500))
        s.close()
        self.assertEqual(self.d("GET", "/mac.txt")[1], b"abcdefg")

    def test_verrous_et_partages(self):
        d = agir(ana, "dossier", nom="Commun")[1]["id"]
        self.assertEqual(self.d("PUT", "/Commun/x.txt", b"1", "bob")[0], 409)            # Bob n'a pas ce dossier chez lui
        ana.ok("POST", "/api/partage/%d" % d, dict(utilisateur_id=ID["bob"], droits="ecriture"))
        p = "/Partagés avec moi/Commun"
        self.assertEqual(self.d("PUT", p + "/x.txt", b"1", "bob")[0], 201)
        self.assertEqual(self.d("GET", "/Commun/x.txt")[1], b"1")
        self.assertIn("Partag", urllib.parse.unquote(self.d("PROPFIND", "/", qui="bob")[1].decode()))
        self.assertEqual(self.d("DELETE", p, qui="bob")[0], 403)
        c, x = self.d("LOCK", "/Commun/x.txt", b'<lockinfo xmlns="DAV:"/>')
        j = self.h["Lock-Token"]
        self.assertEqual(c, 200)
        self.assertEqual(self.d("PUT", p + "/x.txt", b"2", "bob")[0], 423)
        self.assertEqual(self.d("PUT", "/Commun/x.txt", b"3", If="(%s)" % j)[0], 204)
        self.assertEqual(self.d("UNLOCK", "/Commun/x.txt", Lock_Token=j)[0], 204)
        self.assertEqual(self.d("PUT", p + "/x.txt", b"2", "bob")[0], 204)
        ana.ok("POST", "/api/partage/%d" % d, dict(utilisateur_id=ID["bob"], droits="lecture"))
        self.assertEqual(self.d("PUT", p + "/x.txt", b"4", "bob")[0], 403)


class Organiseur(unittest.TestCase):
    def ag(self, cl=None):
        return (cl or ana).ok("GET", "/api/agendas")[0]["id"]

    def evt(self, du, au, cl=None):
        return (cl or ana).ok("GET", "/api/evenements?du=%s&au=%s" % (du, au))

    def test_repetitions(self):
        a = ana.ok("POST", "/api/agendas", dict(nom="Rép"))["id"]
        i = ana.ok("POST", "/api/evenements", dict(agenda_id=a, titre="H", debut="2027-01-04 09:00", fin="2027-01-04 10:00", repetition="semaine", intervalle=2, jusque="2027-03-01"))["id"]
        r = lambda: [e["debut"][:10] for e in self.evt("2027-01-01", "2027-04-01") if e["id"] == i]
        self.assertEqual(r(), ["2027-01-04", "2027-01-18", "2027-02-01", "2027-02-15", "2027-03-01"])
        ana.ok("POST", "/api/evenements", dict(id=i, supprimer=1, date="2027-02-01"))
        self.assertNotIn("2027-02-01", r())
        k = ana.ok("POST", "/api/evenements", dict(agenda_id=a, titre="M", debut="2027-01-31", fin="2027-01-31", journee=1, repetition="mois"))["id"]
        self.assertEqual([e["debut"][:10] for e in self.evt("2027-01-01", "2027-06-02") if e["id"] == k], ["2027-01-31", "2027-03-31", "2027-05-31"])
        t = ana("GET", "/api/agendas/%d.ics" % a, brut=True)[1].decode()
        self.assertIn("DTSTART;TZID=Europe/Paris:20270104T090000", t)
        b = ana.ok("POST", "/api/agendas", dict(nom="Copie"))["id"]
        ana.ok("POST", "/api/agendas/%d/import" % b, dict(texte=t))
        f = lambda x: [(e["titre"], e["debut"], e["fin"], e["journee"]) for e in self.evt("2027-01-01", "2027-12-31") if e["agenda_id"] == x]
        self.assertEqual(f(a), f(b))
        self.assertIn("0 événement(s) ajouté(s), 2 mis à jour", ana.ok("POST", "/api/agendas/%d/import" % b, dict(texte=t))["message"])

    def test_import_ics_autres_logiciels(self):
        b = ana.ok("POST", "/api/agendas", dict(nom="Imp"))["id"]
        t = ("BEGIN:VCALENDAR\r\nBEGIN:VTIMEZONE\r\nTZID:Europe/Paris\r\nBEGIN:STANDARD\r\nDTSTART:19701025T030000\r\nEND:STANDARD\r\nEND:VTIMEZONE\r\nBEGIN:VEVENT\r\nUID:1\r\nDTSTART:20270701T080000Z\r\nDURATION:PT1H30M\r\nSUMMARY;LANGUAGE=fr:Réunion\\, salle\r\n  bleue\r\n"
             "BEGIN:VALARM\r\nSUMMARY:non\r\nTRIGGER:-PT5M\r\nEND:VALARM\r\nEND:VEVENT\r\nBEGIN:VEVENT\r\nUID:2\r\nDTSTART;VALUE=DATE:20270714\r\nSUMMARY:Férié\r\nEND:VEVENT\r\nBEGIN:VEVENT\r\nUID:3\r\nDTSTART;TZID=Europe/Paris:20270705T090000\r\nDTEND;TZID=Europe/Paris:20270705T100000\r\nRRULE:FREQ=DAILY;COUNT=3\r\nSUMMARY:C\r\nEND:VEVENT\r\nBEGIN:VEVENT\r\nSUMMARY:sans date\r\nEND:VEVENT\r\nEND:VCALENDAR")
        self.assertIn("3 événement(s) ajouté(s)", ana.ok("POST", "/api/agendas/%d/import" % b, dict(texte=t))["message"])
        l = {(e["titre"], e["journee"]): e for e in self.evt("2027-07-01", "2027-08-01") if e["agenda_id"] == b}
        self.assertIn(("Réunion, salle bleue", 0), l)
        self.assertEqual(l[("Férié", 1)]["fin"], "2027-07-15 00:00:00")
        self.assertEqual(sum(e["titre"] == "C" for e in self.evt("2027-07-01", "2027-08-01")), 3)

    def test_partage_et_abonnement(self):
        a = self.ag()
        i = ana.ok("POST", "/api/evenements", dict(agenda_id=a, titre="Perso", debut="2028-01-04 09:00"))["id"]
        self.assertEqual(bob("GET", "/api/evenements/%d" % i)[0], 404)
        self.assertEqual(bob("POST", "/api/evenements", dict(id=i, supprimer=1))[0], 404)
        ana.ok("POST", "/api/agendas", dict(id=a, partager=1, utilisateur_id=ID["bob"]))
        self.assertEqual(len(self.evt("2028-01-01", "2028-02-01", bob)), 1)
        self.assertEqual(bob("POST", "/api/evenements", dict(id=i, supprimer=1))[0], 403)
        self.assertEqual(bob("POST", "/api/agendas", dict(id=a, abonnement="creer"))[0], 403)
        j = ana.ok("POST", "/api/agendas", dict(id=a, abonnement="creer"))["jeton"]
        self.assertIsNone([x for x in bob.ok("GET", "/api/agendas") if x["id"] == a][0]["jeton"])
        self.assertIn(b"Perso", Client()("GET", "/ics/%s.ics" % j, brut=True)[1])
        ana.ok("POST", "/api/agendas", dict(id=a, abonnement="arreter"))
        self.assertEqual(Client()("GET", "/ics/%s.ics" % j, brut=True)[0], 404)

    def test_rappel(self):
        d = core.ecrire_date(dt.datetime.now() + dt.timedelta(minutes=5))
        ana.ok("POST", "/api/evenements", dict(agenda_id=self.ag(), titre="Bientôt", debut=d, rappel=10))
        O.rappels()
        O.rappels()
        self.assertEqual(sum("Bientôt" in n["texte"] for n in ana.ok("GET", "/api/notifs")), 1)

    def test_contacts_notes_taches(self):
        i = ana.ok("POST", "/api/o/contact", dict(nom="Du;rand", prenom="Zoé", mail="z@x.example", mobile="06"))["id"]
        self.assertEqual(bob("GET", "/api/o/contact/%d" % i)[0], 404)
        self.assertEqual(bob("PUT", "/api/o/contact/%d" % i, dict(nom="x"))[0], 404)
        self.assertEqual(bob("DELETE", "/api/o/contact/%d" % i)[0], 404)
        self.assertEqual(bob.ok("GET", "/api/o/contact")["total"], 0)
        v = ana("GET", "/api/contacts.vcf", brut=True)[1].decode()
        self.assertIn("0 contact(s) ajouté(s), 1 déjà", ana.ok("POST", "/api/contacts/import", dict(texte=v))["message"])
        self.assertIn("1 contact", bob.ok("POST", "/api/contacts/import", dict(texte=v))["message"])
        c = bob.ok("GET", "/api/o/contact")["lignes"][0]
        self.assertEqual((c["nom"], c["prenom"], c["mobile"]), ("Du;rand", "Zoé", "06"))
        n = ana.ok("POST", "/api/notes", dict(titre="t", texte="x"))["id"]
        self.assertEqual(bob("POST", "/api/notes", dict(id=n, texte="y"))[0], 404)
        t = ana.ok("POST", "/api/taches", dict(titre="t", echeance="2027-01-01"))["id"]
        self.assertEqual(bob("POST", "/api/taches", dict(id=t, faite=1))[0], 404)
        ana.ok("POST", "/api/taches", dict(id=t, faite=1))
        self.assertTrue(ana.ok("GET", "/api/recherche?q=zoe"))
        ana.ok("GET", "/api/accueil_cloud")


if __name__ == "__main__":
    unittest.main(verbosity=1)
