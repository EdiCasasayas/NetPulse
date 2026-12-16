import json
import os
import tempfile
import unittest

from netpulse import analyzer, cli, io_handler, scorer
from netpulse.models import ConnectionSession, NetworkMetrics, PacketSample

DATA = os.path.join(os.path.dirname(__file__), "..", "data")


def fer_sessio(valors):
    return ConnectionSession("prova", [PacketSample(i + 1, v) for i, v in enumerate(valors)])


class TestAnalyzer(unittest.TestCase):

    def test_mitjana_min_max(self):
        m = analyzer.analyze(fer_sessio([10, 20, 30]))
        self.assertAlmostEqual(m.avg_ms, 20)
        self.assertEqual(m.min_ms, 10)
        self.assertEqual(m.max_ms, 30)

    def test_jitter(self):
        # |20-10| + |15-20| = 15 -> 15 / 2 = 7.5
        self.assertAlmostEqual(analyzer.jitter([10, 20, 15]), 7.5)

    def test_perdua(self):
        m = analyzer.analyze(fer_sessio([10, None, 20, None]))
        self.assertEqual(m.lost, 2)
        self.assertAlmostEqual(m.loss_pct(), 50.0)

    def test_tots_perduts(self):
        m = analyzer.analyze(fer_sessio([None, None, None]))
        self.assertEqual(m.loss_pct(), 100.0)
        self.assertEqual(m.avg_ms, 0.0)


class TestScorer(unittest.TestCase):

    def test_subscore_limits(self):
        self.assertEqual(scorer.subscore(10, 30, 150), 100.0)
        self.assertEqual(scorer.subscore(200, 30, 150), 0.0)
        self.assertAlmostEqual(scorer.subscore(90, 30, 150), 50.0)

    def test_categories(self):
        self.assertEqual(scorer.category(90), "Excel·lent")
        self.assertEqual(scorer.category(70), "Acceptable")
        self.assertEqual(scorer.category(50), "Deficient")
        self.assertEqual(scorer.category(10), "Crítica")

    def test_connexio_perfecta(self):
        m = NetworkMetrics(10, 9, 11, 1, 100, 0)
        for ev in scorer.evaluate_all(m):
            self.assertEqual(ev.category, "Excel·lent")

    def test_capping(self):
        # latencia i jitter perfectes pero un 50 % de perdua
        m = NetworkMetrics(10, 9, 11, 1, 100, 50)
        for ev in scorer.evaluate_all(m):
            self.assertLessEqual(ev.score, scorer.CRITICAL_CAP)
            self.assertEqual(ev.category, "Crítica")


class TestIoHandler(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def fitxer(self, nom, text):
        path = os.path.join(self.tmp.name, nom)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def test_csv_format_l2(self):
        path = self.fitxer("l2.csv", "latencia\n12.5\n-1\n14\n")
        s = io_handler.load_session(path)
        self.assertEqual(s.sent_count(), 3)
        self.assertEqual(s.lost_count(), 1)

    def test_json(self):
        path = self.fitxer("t.json", json.dumps({"connection_type": "Wi-Fi", "samples": [10, None, 12]}))
        s = io_handler.load_session(path)
        self.assertEqual(s.connection_type, "Wi-Fi")
        self.assertEqual(s.lost_count(), 1)

    def test_valor_no_numeric(self):
        path = self.fitxer("e.csv", "latency_ms\n12\nabc\n")
        with self.assertRaises(io_handler.TraceFormatError):
            io_handler.load_session(path)

    def test_fitxer_no_existeix(self):
        with self.assertRaises(FileNotFoundError):
            io_handler.load_session(os.path.join(self.tmp.name, "no_hi_es.csv"))

    def test_extensio_no_suportada(self):
        path = self.fitxer("t.txt", "12\n13\n")
        with self.assertRaises(io_handler.TraceFormatError):
            io_handler.load_session(path)

    def test_fitxer_buit(self):
        path = self.fitxer("buit.csv", "")
        with self.assertRaises(io_handler.TraceFormatError):
            io_handler.load_session(path)


class TestFluxComplet(unittest.TestCase):

    def test_ethernet_millor_que_mobil(self):
        eth = cli.run_analysis(os.path.join(DATA, "ethernet_casa.csv"))
        mob = cli.run_analysis(os.path.join(DATA, "mobil_4g.json"))
        for e, m in zip(eth.evaluations, mob.evaluations):
            self.assertGreater(e.score, m.score)
        self.assertTrue(len(mob.recommendations) > 0)


if __name__ == "__main__":
    unittest.main()
