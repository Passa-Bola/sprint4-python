import requests
import json
import os

# --- CONFIGURAÇÕES DA API ---
API_KEY = "4705a32acd79d708e8ad2d69c55523d5"
BASE_URL = "https://v3.football.api-sports.io"
HEADERS = {
    'x-rapidapi-host': "v3.football.api-sports.io",
    'x-rapidapi-key': API_KEY
}

caminho_arquivo = "favoritas.json"


def forcar_escolha(msg, lista, erro):
    """
    Exibe uma mensagem e obriga o usuário a escolher um valor presente em 'lista'.
    Caso digite algo inválido, mostra a mensagem de erro e pergunta novamente.
    """
    escolha = input(f"\n{msg}\n-> ")
    while escolha not in lista:
        print(f'\n{erro}')
        escolha = input(f"{msg}\n-> ")
    return escolha


def consultar_id(escolha, lista):
    """
    Retorna o índice do item 'escolha' dentro da lista.
    Usado para mapear o que o usuário digitou ao ID correspondente.
    """
    return lista.index(escolha)


def criar_lista(informacoes, chave, campo):
    """
    Cria uma lista simples contendo apenas os valores de um campo específico.
    """
    lista = []
    for objeto in informacoes:
        # Acessa o valor do campo dentro da chave e adiciona à lista
        lista.append(objeto[chave][campo])
    return lista


def obter_dados_api(endpoint, params):
    """
    Faz uma requisição GET para a API-Football.
    - endpoint: o recurso da API (ex: 'teams', 'players')
    - params: parâmetros da consulta (ex: {'league': 74, 'season': 2023})
    Retorna os dados já convertidos para dicionário Python.
    """
    url = f'{BASE_URL}/{endpoint}'
    try:
        response = requests.get(url, headers=HEADERS, params=params, timeout=10)
        response.raise_for_status()  # Lança exceção para status de erro (4xx ou 5xx)
        dados = response.json()

        # Se a API retornou erros explícitos
        if dados.get('errors') and dados['errors']:
            print(f"Erro retornado pela API: {dados.get('errors')}")
            return None

        # Caso especial: estatísticas de uma jogadora específica (retorna 1 objeto só)
        if endpoint == 'players' and 'id' in params:
            if dados.get("response"):
                # Retorna o primeiro (e único) objeto da lista de resposta
                return dados["response"][0]
            else:
                return None

        # Retorna lista padrão (times, jogadoras, etc.)
        return dados.get('response', [])

    except requests.exceptions.HTTPError as errh:
        if response.status_code == 401:
            print("❌ Erro de autenticação: verifique sua API KEY.")
        elif response.status_code == 404:
            print("⚠️ Dados não encontrados para esta consulta.")
        elif response.status_code == 429:
            print("🚫 Limite de requisições atingido! Tente novamente mais tarde.")
        else:
            print(f"❌ Erro HTTP: {errh}")

    except requests.exceptions.ConnectionError as errc:
        print(f"❌ Erro de Conexão: {errc}")

    except requests.exceptions.Timeout as errt:
        print(f"❌ Timeout da Requisição: {errt}")

    except requests.exceptions.RequestException as err:
        print(f"❌ Erro Inesperado na Requisição: {err}")

    except json.JSONDecodeError:
        print("❌ Erro ao decodificar a resposta JSON da API.")

    return None


# --- FUNÇÕES DE PERSISTÊNCIA (CRUD) ---

def carregar_conteudo():
    """Carrega a lista de jogadoras favoritas do arquivo JSON."""
    if not os.path.exists(caminho_arquivo):
        return []
    try:
        with open(caminho_arquivo, 'r', encoding='utf-8') as arquivo:
            return json.load(arquivo)
    except json.JSONDecodeError:
        print(f"⚠️ Aviso: O arquivo {caminho_arquivo} está vazio.")
        return []
    except IOError as e:
        print(f"❌ Erro de I/O ao carregar conteúdo: {e}")
        return []


def salvar_conteudo(conteudo):
    """Salva a lista de jogadoras favoritas no arquivo JSON."""
    try:
        with open(caminho_arquivo, 'w', encoding='utf-8') as arquivo:
            json.dump(conteudo, arquivo, indent=4, ensure_ascii=False)
        return True
    except IOError as e:
        print(f"❌ Erro de I/O ao salvar conteúdo: {e}")
        return False


def adicionar_conteudo(dados):
    """Adiciona uma nova jogadora à lista de favoritas."""
    conteudo = carregar_conteudo()

    # Gera um ID simples
    novo_id = 1

    if conteudo:
        maior_id = 0
        for item in conteudo:
            if item['id'] > maior_id:
                maior_id = item['id']
        novo_id = maior_id + 1

    dados['id'] = novo_id
    conteudo.append(dados)

    if salvar_conteudo(conteudo):
        print(f"✅ Jogadora '{dados['nome']}' adicionada às favoritas com ID: {novo_id}.")
        return True
    return False


def listar_favoritas(termo_busca=None):
    """Lista todas as favoritas ou filtra por termo de busca"""
    favoritas = carregar_conteudo()

    if not favoritas:
        print("A lista de jogadoras favoritas está vazia.")
        return []

    if termo_busca:
        resultados = []

        for fav in favoritas:
            if termo_busca in fav['nome'] or termo_busca in fav['apelido'] or termo_busca in fav['observacao']:
                resultados.append(fav)

    else:
        resultados = favoritas

    if not resultados:
        if termo_busca:
            print(f"Nenhuma jogadora favorita encontrada com o termo: '{termo_busca}'.")
        else:
            # Esse tratamento de erro nunca será alcançado, mas será mantido por segurança
            print("Nenhuma jogadora favorita encontrada.")
        return []

    # Exibição para cada jogadora favorita
    print("\n--- Jogadoras Favoritas ---")

    for i, fav in enumerate(resultados):
        exibir_jogadora(f"FAVORITA #{i + 1}", fav)

    return resultados

def exibir_jogadora(msg, lista):
    print(f"\n✨ {msg} - ID: {lista['id']} ✨")
    print("=" * 40)
    print(f"Nome/Apelido: {lista['nome']} ({lista['apelido']})")
    print(f"  > Clube: {lista['clube']} | Ano: {lista['ano']}")
    print(f"  > Observação: {lista['observacao']}")
    print("-" * 40)

def atualizar_favorita(favoritas):
    """Permite ao usuário alterar apelido ou observação de uma favorita."""
    if not favoritas:
        print("Não há jogadoras favoritas para atualizar.")
        return

    while True:
        try:
            id_alvo = int(input("\nDigite o ID da jogadora favorita que deseja alterar (ou 0 para cancelar): "))
            if id_alvo == 0:
                print("Operação de alteração cancelada.")
                return

            jogadora_alvo = None
            for fav in favoritas:
                if fav['id'] == id_alvo:
                    jogadora_alvo = fav
                    break

            if jogadora_alvo:

                exibir_jogadora("JOGADORA FAVORITA", jogadora_alvo)

                novo_apelido = input("Novo Apelido (deixe em branco para manter): ").strip()
                nova_observacao = input("Nova Observação (deixe em branco para manter): ").strip()

                if novo_apelido:
                    jogadora_alvo['apelido'] = novo_apelido
                if nova_observacao:
                    jogadora_alvo['observacao'] = nova_observacao

                if salvar_conteudo(favoritas):
                    print(f"✅ Jogadora ID {id_alvo} atualizada com sucesso.")
                return
            else:
                print(f"❌ ID {id_alvo} não encontrado na lista de favoritas.")

        except ValueError:
            print("❌ Entrada inválida. Por favor, digite um número inteiro para o ID.")
        except Exception as e:
            print(f"❌ Ocorreu um erro inesperado: {e}")
            return


def excluir_favorita(favoritas):
    """Remove uma jogadora da lista de favoritas."""
    if not favoritas:
        print("Não há jogadoras favoritas para excluir.")
        return

    while True:
        try:
            id_alvo = int(input("\nDigite o ID da jogadora favorita que deseja excluir (ou 0 para cancelar): "))
            if id_alvo == 0:
                print("Operação de exclusão cancelada.")
                return

            nova_lista = []
            encontrado = False
            for fav in favoritas:
                if fav['id'] != id_alvo:
                    nova_lista.append(fav)
                else:
                    encontrado = True

            if encontrado:
                if salvar_conteudo(nova_lista):
                    print(f"✅ Jogadora ID {id_alvo} excluída com sucesso.")
                return
            else:
                print(f"❌ ID {id_alvo} não encontrado na lista de favoritas.")

        except ValueError:
            print("❌ Entrada inválida. Por favor, digite um número inteiro para o ID.")
        except Exception as e:
            print(f"❌ Ocorreu um erro inesperado: {e}")
            return


def menu_crud():
    """Exibe o menu de operações CRUD e executa a função escolhida."""
    while True:
        print("\n--- Menu de Favoritas ---")
        print("1 - Listar todas as favoritas")
        print("2 - Pesquisar favorita (por nome, apelido ou observação)")
        print("3 - Alterar apelido/observação de uma favorita")
        print("4 - Excluir favorita")
        print("5 - Voltar ao menu principal")

        escolha = forcar_escolha("Escolha uma opção:", ['1', '2', '3', '4', '5'], "Opção inválida.")

        if escolha == '1':
            listar_favoritas()
        elif escolha == '2':
            termo = input("Digite o termo de busca (nome, apelido ou observação): ")
            listar_favoritas(termo)
        elif escolha == '3':
            favoritas = listar_favoritas()
            atualizar_favorita(favoritas)
        elif escolha == '4':
            favoritas = listar_favoritas()
            excluir_favorita(favoritas)
        elif escolha == '5':
            break


def perguntar_adicionar_favorita(jogadora_info, estatisticas, escolhaTime, temporada):
    """
    Pergunta ao usuário se deseja adicionar a jogadora recém-consultada como favorita.
    """
    resposta = forcar_escolha("Deseja adicionar esta jogadora às favoritas? [s/n]", ['s', 'n'], "Digite 's' ou 'n'.")

    if resposta == 's':
        apelido = input("Digite um apelido para a jogadora (opcional, deixe em branco para pular): ").strip()
        observacao = input("Digite uma observação sobre a jogadora (opcional, deixe em branco para pular): ").strip()

        # Prepara os dados para salvar
        dados_favorita = {
            'nome': jogadora_info['firstname'] + ' ' + jogadora_info['lastname'],
            'clube': escolhaTime,
            'ano': temporada,
            'apelido': apelido,
            'observacao': observacao,
            'estatisticas': {
                'posicao': estatisticas['games']['position'],
                'partidas': estatisticas['games']['appearences'],
                'gols': estatisticas['goals']['total'] or 0,
                'assistencias': estatisticas['goals']['assists'] or 0
            }
        }
        adicionar_conteudo(dados_favorita)


def consultar_jogadoras(liga, anos):
    """Função para o fluxo de consulta de jogadoras via API."""
    print("\n--- Consulta de Futebol Feminino ---")

    # 1) Escolher temporada
    temporada = forcar_escolha(f'Qual temporada deseja consultar? {anos}', anos, 'Temporada não está na lista!')

    # 2) Buscar times dessa temporada
    times = obter_dados_api('teams', {'league': liga, 'season': temporada})

    # 3) Tratamento de Erro do item 2
    if not times:
        print("Nenhum time encontrado para esta temporada")
        return

    # 4) Cria uma lista apenas com os nomes dos times
    nomesTimes = criar_lista(times, 'team', 'name')

    # 5) Lista os times encontrados
    print("\nTimes encontrados:")
    for item in times:
        print(f"{item['team']['name']}")

    # 6) Escolher um time e identificar o id do mesmo para achá-lo na API
    escolhaTime = forcar_escolha('Qual time você deseja consultar as jogadoras?', nomesTimes, 'Time não está na lista!')
    idTimeEscolhido = consultar_id(escolhaTime, nomesTimes)
    timeEscolhido = times[idTimeEscolhido]['team']['id']

    # 7) Buscar jogadoras do time
    print(f"\nBuscando jogadoras do time: {escolhaTime}")
    jogadoras = obter_dados_api('players', {'team': timeEscolhido, 'season': temporada})

    # 8) Tratamento de erro do item 7
    if not jogadoras:
        print("Nenhuma jogadora encontrada para este time.")
        return

    # 9) Lista as jogadoras encontradas do time escolhido, junto de suas respectivas nacionalidades
    print(f"\nJogadoras do {escolhaTime}:")
    nomesJogadoras = []
    for item in jogadoras:
        jogadora = item['player']
        nomesJogadoras.append(jogadora['name'])
        print(f"Nome: {jogadora['name']}, Nacionalidade: {jogadora['nationality']}")

    # 10) Escolher uma jogadora e identificar o id da mesma para achá-la na API
    escolhaJogadora = forcar_escolha('Qual jogadora você deseja consultar as estatísticas?', nomesJogadoras, 'Jogadora não está na lista!')


    # Encontra o ID da jogadora escolhida na lista original 'jogadoras'
    jogadora_api_id = None
    for item in jogadoras:
        if item['player']['name'] == escolhaJogadora:
            jogadora_api_id = item['player']['id']
            break

    # Verifica se o ID foi encontrado antes de continuar o código
    if jogadora_api_id is None:
        print(f"Erro: ID da jogadora {escolhaJogadora} não encontrado.")
        return

    # 11) Buscar estatísticas da jogadora
    print(f"\nBuscando estatísticas da jogadora: {escolhaJogadora}...")
    stats = obter_dados_api('players', {'id': jogadora_api_id, 'season': temporada})

    # 12) Verifica se a consulta retornou dados (stats) e se dentro desses dados existe a chave "statistics"
    if stats and stats.get('statistics'):
        jogadora_info = stats['player']
        estatisticas = stats['statistics'][0]

        # 13) Exibe principais estatísticas
        print(f"\n--- Estatísticas de {jogadora_info.get('firstname', '')} {jogadora_info.get('lastname', '')} ({jogadora_info['name']}) ---")
        print(f"Time: {estatisticas['team']['name']}")
        print(f"Liga: {estatisticas['league']['name']}")
        print(f"Posição: {estatisticas['games']['position']}")
        print(f"Partidas Jogadas: {estatisticas['games']['appearences']}")
        print(f"Gols: {estatisticas['goals']['total'] or 0}")
        print(f"Assistências: {estatisticas['goals']['assists'] or 0}")

        # 14) Pergunta se quer adicionar aos favoritos
        perguntar_adicionar_favorita(jogadora_info, estatisticas, escolhaTime, temporada)
    else:
        # 15) Se dentro dos dados não existir as estatísticas da jogadora, printa que não foram encontradas
        print("Não foram encontradas estatísticas para esta jogadora na temporada selecionada.")


# --- PROGRAMA PRINCIPAL ---
print("\nBem-vindo ao canal de informações do Brasileirão Feminino! ⚽")
liga = 74  # ID fixo da liga (Brasileirão Feminino)
anos = ["2021", "2022", "2023"]

while True:
    print("\n--- Menu Principal ---")
    print("1 - Consultar estatísticas de jogadoras")
    print("2 - Gerenciar jogadoras favoritas")
    print("3 - Sair")

    escolha_menu = forcar_escolha("Escolha uma opção:", ['1', '2', '3'], "Opção inválida.")

    if escolha_menu == '1':
        consultar_jogadoras(liga, anos)
    elif escolha_menu == '2':
        menu_crud()
    elif escolha_menu == '3':
        print("\n🚧 Encerrando o sistema...")
        break