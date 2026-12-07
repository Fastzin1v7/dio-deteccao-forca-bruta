import unittest
from pathlib import Path
from detector import detectar, ler_csv

class TestDetector(unittest.TestCase):
    def test_amostra(self):
        caminho = Path(__file__).with_name("logs_exemplo.csv")
        self.assertEqual(detectar(ler_csv(caminho)),
                         [{"segundo": 29, "servico": "web",
                           "conta": "conta_demo_a", "falhas": 5}])

    def test_falhas_expiram(self):
        self.assertEqual(detectar([(0, "web", "x", "falha"),
                                   (61, "web", "x", "falha")], limite=2), [])

    def test_sucesso_encerra_sequencia(self):
        self.assertEqual(detectar([(0, "smb", "x", "falha"), (1, "smb", "x", "sucesso"),
                                   (2, "smb", "x", "falha")], limite=2), [])

    def test_servicos_e_contas_independentes(self):
        self.assertEqual(detectar([(0, "ftp", "x", "falha"), (1, "web", "x", "falha"),
                                   (2, "ftp", "y", "falha")], limite=2), [])

    def test_limiar_e_fronteira_inclusiva(self):
        eventos = [(t, "web", "x", "falha") for t in (0, 60, 60)]
        self.assertEqual(detectar(eventos, limite=2),
                         [{"segundo": 60, "servico": "web", "conta": "x", "falhas": 2}])

if __name__ == "__main__":
    unittest.main()
