
import random
import math

class Agente:
    def __init__(self, tamanho_mundo):
        self.pos = [0, 0]
        self.flechas = 1
        self.ouro = False
        self.vivo = True
        self.tamanho_mundo = tamanho_mundo
        self.flecha_usada = False
        self.memoria = [["?" for _ in range(tamanho_mundo)] for _ in range(tamanho_mundo)]
        self.memoria[0][0] = "V" 
        self.passos = 0
        self.historico_pos = [[0, 0]]
        self.dist_anterior_ouro = float("inf") # Adicionado para calcular fitness

    def reset(self):
        self.__init__(self.tamanho_mundo)
    
    def decidir_acao(self, percepcoes):
        self.passos += 1
        self.atualizar_memoria(percepcoes)

        if self.ouro and self.pos == [0, 0]:
            return "sair"
            
        if self.ouro and self.pos != [0,0]:
            x, y = self.pos
            if x > 0:
                return f"mover_{x-1},{y}"
            elif y > 0:
                return f"mover_{x},{y-1}"
            
        if "fedor" in percepcoes and not self.flecha_usada:
            self.historico_pos.append(self.pos)
            return "atirar"
            
        if "brilho" in percepcoes:
            self.historico_pos.append(self.pos)
            return "pegar"

        x, y = self.pos
        vizinhos = self.obter_vizinhos(x, y)
        random.shuffle(vizinhos)
        
        for vx, vy in vizinhos:
            if self.memoria[vx][vy] == "?":
                is_safe_inferido = True
                for viz_viz in self.obter_vizinhos(vx, vy):
                    if self.memoria[viz_viz[0]][viz_viz[1]] in ["B", "F"]:
                        is_safe_inferido = False
                        break
                if is_safe_inferido:
                    self.historico_pos.append(self.pos)
                    return f"mover_{vx},{vy}"
        
        if len(self.historico_pos) > 1:
            pos_anterior = self.historico_pos.pop()
            if pos_anterior != self.pos:
                return f"mover_{pos_anterior[0]},{pos_anterior[1]}"
        
        return "mover_aleatorio"

    def atualizar_memoria(self, percepcoes):
        x, y = self.pos
        self.memoria[x][y] = "V"

        for vizinho_x, vizinho_y in self.obter_vizinhos(x, y):
            if "brisa" in percepcoes and self.memoria[vizinho_x][vizinho_y] == "?":
                self.memoria[vizinho_x][vizinho_y] = "B"
            elif "fedor" in percepcoes and self.memoria[vizinho_x][vizinho_y] == "?":
                self.memoria[vizinho_x][vizinho_y] = "F"
            
    def obter_vizinhos(self, x, y):
        vizinhos = []
        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.tamanho_mundo and 0 <= ny < self.tamanho_mundo:
                vizinhos.append((nx, ny))
        return vizinhos
  
    def executar_acao(self, acao, mundo):
        if acao == "mover_aleatorio":
            direcoes = ["cima", "baixo", "esquerda", "direita"]
            direcao = random.choice(direcoes)
            self.mover(direcao, len(mundo))
        elif acao.startswith("mover_"):
            # Ação de movimento específica (ex: "mover_1,2")
            try:
                coords = acao.split("_")[1].split(",")
                target_x, target_y = int(coords[0]), int(coords[1])
                # Verifica se o movimento é para uma célula adjacente
                if abs(self.pos[0] - target_x) + abs(self.pos[1] - target_y) == 1:
                    self.pos = [target_x, target_y]
                else:
                    # Se não for adjacente, move aleatoriamente ou considera ação inválida
                    direcoes = ["cima", "baixo", "esquerda", "direita"]
                    direcao = random.choice(direcoes)
                    self.mover(direcao, len(mundo))
            except (ValueError, IndexError):
                # Lida com formato inválido da ação de movimento
                direcoes = ["cima", "baixo", "esquerda", "direita"]
                direcao = random.choice(direcoes)
                self.mover(direcao, len(mundo))
        elif acao == "atirar":
            self.atirar_inteligentemente(mundo)
            self.flecha_usada = True
        elif acao == "pegar":
            self.pegar_ouro(mundo)
        elif acao == "sair":
            return True
        elif acao == "voltar_para_casa":
            self.pos = [0, 0]
            
        return False
    
    def atirar_inteligentemente(self, mundo):
        x, y = self.pos
        direcao_alvo = None
        for i, j in self.obter_vizinhos(x, y):
            if self.memoria[i][j] == "F":
                if i > x: direcao_alvo = "baixo"
                elif i < x: direcao_alvo = "cima"
                elif j > y: direcao_alvo = "direita"
                elif j < y: direcao_alvo = "esquerda"
                break
        
        if direcao_alvo and self.flechas > 0:
            self.atirar(mundo, direcao_alvo)
        
    def mover(self, direcao, tamanho_mundo):
        x, y = self.pos
        if direcao == "cima" and x > 0:
            self.pos[0] -= 1
        elif direcao == "baixo" and x < tamanho_mundo - 1:
            self.pos[0] += 1
        elif direcao == "esquerda" and y > 0:
            self.pos[1] -= 1
        elif direcao == "direita" and y < tamanho_mundo - 1:
            self.pos[1] += 1

    def pegar_ouro(self, mundo):
        x, y = self.pos
        if mundo[x][y] == "O":
            self.ouro = True
            mundo[x][y] = "-" 
            print("Você pegou o ouro!")

    def atirar(self, mundo, direcao):
        if self.flechas == 0:
            return
        self.flechas -= 1
        x, y = self.pos

        if direcao == "cima":
            for i in range(x - 1, -1, -1):
                if mundo[i][y] == "W":
                    mundo[i][y] = "-"
                    print("Você matou o Wumpus!")
                    return
        elif direcao == "baixo":
            for i in range(x + 1, len(mundo)):
                if mundo[i][y] == "W":
                    mundo[i][y] = "-"
                    print("Você matou o Wumpus!")
                    return
        elif direcao == "esquerda":
            for j in range(y - 1, -1, -1):
                if mundo[x][j] == "W":
                    mundo[x][j] = "-"
                    print("Você matou o Wumpus!")
                    return
        elif direcao == "direita":
            for j in range(y + 1, len(mundo[0])):
                if mundo[x][j] == "W":
                    mundo[x][j] = "-"
                    print("Você matou o Wumpus!")
                    return
        print("Você atirou, mas não acertou nada.")

class AgenteGenetico(Agente):
    def __init__(self, tamanho_mundo, cromossomo):
        self.cromossomo = cromossomo
        super().__init__(tamanho_mundo)
        self.pontuacao = 0

    def reset(self):
        # Reinicia o agente, mas mantém o cromossomo para a próxima avaliação
        self.__init__(self.tamanho_mundo, self.cromossomo) # Chama o init da própria classe

    def decidir_acao(self, percepcoes):
        # Mapeia as percepções para um índice do cromossomo
        # O cromossomo agora tem 10 posições, vamos usar isso de forma mais granular
        # Ações possíveis: "mover_aleatorio", "atirar", "pegar", "voltar_para_casa", "sair"

        # Prioridade 1: Ouro
        if "brilho" in percepcoes:
            return self.cromossomo[0] # Ação para brilho (ex: pegar)
        
        # Prioridade 2: Perigo (Wumpus ou Poço)
        if "fedor" in percepcoes and self.flechas > 0: # Se há fedor e flechas
            return self.cromossomo[1] # Ação para fedor (ex: atirar)
        if "brisa" in percepcoes: # Se há brisa
            return self.cromossomo[2] # Ação para brisa (ex: mover para longe)

        # Prioridade 3: Perigo inferido (baseado na memória)
        x, y = self.pos
        vizinhos_memoria = self.obter_vizinhos(x, y)
        for vx, vy in vizinhos_memoria:
            if self.memoria[vx][vy] == "F": # Fedor em célula adjacente (inferido)
                return self.cromossomo[3] # Ação para fedor adjacente (ex: atirar ou mover para longe)
            if self.memoria[vx][vy] == "B": # Brisa em célula adjacente (inferido)
                return self.cromossomo[4] # Ação para brisa adjacente (ex: mover para longe)

        # Prioridade 4: Explorar (células desconhecidas)
        for vx, vy in vizinhos_memoria:
            if self.memoria[vx][vy] == "?": # Célula desconhecida
                return self.cromossomo[5] # Ação para explorar (ex: mover para célula desconhecida)

        # Prioridade 5: Voltar para casa (se pegou o ouro e não está em 0,0)
        if self.ouro and self.pos != [0,0]:
            return self.cromossomo[6] # Ação para voltar para casa

        # Prioridade 6: Movimento geral ou sem percepções/opções claras
        if not percepcoes: # Sem percepções imediatas
            return self.cromossomo[7] # Ação para sem percepções (ex: mover aleatório)
        
        # Outras combinações de percepções ou situações não cobertas acima
        # Usar a última posição do cromossomo para uma ação padrão ou de fallback
        return self.cromossomo[9] # Ação para outras situações (ex: mover aleatório ou voltar)


