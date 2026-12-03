# seed.py — dados de exemplo para testar a app (python3 seed.py).
# Seguro de repetir: só acrescenta o que ainda não existe.
from app import app, db
from models import Cliente, Viatura, Tecnico, Peca, Orcamento

CLIENTES = [
    ("Ana Ferreira", "123456789", "912345678", "ana@exemplo.pt", "Rua das Flores 10, Almada"),
    ("Bruno Costa", "234567891", "923456789", "bruno@exemplo.pt", "Av. da Liberdade 5, Lisboa"),
    ("Carla Matos", "345678912", "934567891", "carla@exemplo.pt", "Rua do Sol 22, Setúbal"),
]
VIATURAS = [
    ("AA-11-BB", "Renault", "Clio", 2018, "Azul", 85000, "123456789"),
    ("CC-22-DD", "Opel", "Corsa", 2015, "Branco", 140000, "123456789"),
    ("EE-33-FF", "Toyota", "Yaris", 2020, "Vermelho", 42000, "234567891"),
    ("GG-44-HH", "Seat", "Ibiza", 2012, "Preto", 175000, "345678912"),
]
TECNICOS = [("Rui Almeida", "Mecânica geral", 25.0), ("Sofia Neves", "Eletricidade", 30.0)]
PECAS = [
    ("REF-1", "Pastilhas de travão", 10, 5, 12.5, 25.0, "AutoPeças SA"),
    ("REF-2", "Filtro de óleo", 20, 5, 4.0, 9.5, "AutoPeças SA"),
    ("REF-3", "Correia de distribuição", 3, 4, 35.0, 70.0, "Peças & Cia"),
]

# (NIF do cliente, descrição, estado, total em €) — 3 estados diferentes para a demonstração
ORCAMENTOS = [
    ("123456789", "Revisão completa + troca de óleo", "Aprovado", 180.00),
    ("123456789", "Substituição de pastilhas de travão", "Pendente", 95.50),
    ("234567891", "Correia de distribuição", "Rejeitado", 420.00),
    ("345678912", "Diagnóstico elétrico", "Pendente", 60.00),
    ("123456789", "Troca de pneus", "Pendente", 240.00),
    ("123456789", "Alinhamento da direção", "Pendente", 45.00),
    ("234567891", "Substituição da bateria", "Pendente", 120.00),
    ("234567891", "Revisão do ar condicionado", "Pendente", 85.00),
    ("345678912", "Substituição de amortecedores", "Pendente", 310.00),
    ("345678912", "Troca de filtro de ar", "Pendente", 30.00),
    ("123456789", "Verificação dos travões", "Pendente", 55.00),
]

def main():
    with app.app_context():
        for nome, nif, tel, email, morada in CLIENTES:
            if Cliente.query.filter_by(nif=nif).first() is None:
                db.session.add(Cliente(nome=nome, nif=nif, telefone=tel,
                                       email=email, morada=morada))
        db.session.commit()
        for mat, marca, modelo, ano, cor, km, nif in VIATURAS:
            if Viatura.query.filter_by(matricula=mat).first() is None:
                dono = Cliente.query.filter_by(nif=nif).first()
                db.session.add(Viatura(matricula=mat, marca=marca, modelo=modelo,
                                       ano=ano, cor=cor, km_entrada=km,
                                       cliente_id=dono.id))
        for nome, esp, custo in TECNICOS:
            if Tecnico.query.filter_by(nome=nome).first() is None:
                db.session.add(Tecnico(nome=nome, especialidade=esp, custo_hora=custo))
        for ref, nome, stock, minimo, compra, venda, forn in PECAS:
            if Peca.query.filter_by(referencia=ref).first() is None:
                db.session.add(Peca(referencia=ref, nome=nome, stock_atual=stock,
                                    stock_minimo=minimo, preco_compra=compra,
                                    preco_venda=venda, fornecedor=forn))
        db.session.commit()
        for nif, descricao, estado, total in ORCAMENTOS:
            if Orcamento.query.filter_by(descricao=descricao).first() is None:
                dono = Cliente.query.filter_by(nif=nif).first()
                db.session.add(Orcamento(cliente_id=dono.id, descricao=descricao,
                                         estado=estado, total=total))
        db.session.commit()
        print("Dados de exemplo prontos.")


if __name__ == "__main__":
    main()
