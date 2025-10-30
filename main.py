import ipaddress
import flet as ft

def main(page: ft.Page):
    page.title = "Calculadora de IP"
    page.window_width = 480
    page.window_height = 640
    page.vertical_alignment = ft.MainAxisAlignment.START
    page.padding = 20

    # Controle de tema
    def toggle_theme(e):
        page.theme_mode = ft.ThemeMode.DARK if e.control.value else ft.ThemeMode.LIGHT
        page.update()

    # Entrada do IP
    ip_input = ft.TextField(
        label="Endereço IP",
        hint_text="Ex: 192.168.10.0",
        width=320
    )

    mask_dropdown = ft.Dropdown(
    label="Máscara de Sub-rede (/)",
    width=140,
    value="24"
    )

# Adiciona as opções depois
    mask_dropdown.options = [
    ft.dropdown.Option(text=f"/{i}", key=str(i)) for i in range(8, 32)
]



    # Dropdown para classe IP
    class_dropdown = ft.Dropdown(
        label="Escolher Classe IP",
        width=180,
        options=[
            ft.dropdown.Option("Classe A"),
            ft.dropdown.Option("Classe B"),
            ft.dropdown.Option("Classe C"),
        ]
    )

    # Função para preencher IP baseado na classe
    def preencher_ip_por_classe(e):
        classe = class_dropdown.value
        if classe == "Classe A":
            ip_input.value = "10.0.0.0"
        elif classe == "Classe B":
            ip_input.value = "172.16.0.0"
        elif classe == "Classe C":
            ip_input.value = "192.168.0.0"
        page.update()

    class_dropdown.on_change = preencher_ip_por_classe

    # Área para mostrar resultados (Container para conteúdo dinâmico)
    resultado = ft.Container(width=400)

    # Função que calcula e mostra dados
    def calcular(e):
        ip = ip_input.value.strip()
        mask = mask_dropdown.value
        if not ip:
            resultado.content = ft.Text("Por favor, insira um endereço IP.")
            page.update()
            return
        try:
            rede = ipaddress.IPv4Network(f"{ip}/{mask}", strict=False)
        except Exception as ex:
            resultado.content = ft.Text(f"Erro: {ex}")
            page.update()
            return

        endereco_rede = str(rede.network_address)
        broadcast = str(rede.broadcast_address)
        hosts = list(rede.hosts())
        qtd_hosts = len(hosts)
        primeiro_host = str(hosts[0]) if hosts else "N/A"
        ultimo_host = str(hosts[-1]) if hosts else "N/A"

        # Lista de sub-redes /28
        subnets_list = []
        try:
            subnets = list(rede.subnets())
            for s in subnets:
                subnets_list.append(str(s))
        except Exception:
            subnets_list = ["Não foi possível gerar sub-redes /28 para esta rede."]

        # Dividir a lista de sub-redes em duas colunas
        mid = (len(subnets_list) + 1) // 2
        col1 = subnets_list[:mid]
        col2 = subnets_list[mid:]

        col1_texts = [ft.Text(subnet) for subnet in col1]
        col2_texts = [ft.Text(subnet) for subnet in col2]

        # Construir o conteúdo com as informações e as sub-redes em 2 colunas
        resultado.content = ft.Column([
            ft.Text(f"Endereço de Rede: {endereco_rede}/{mask}", weight=ft.FontWeight.BOLD),
            ft.Text(f"Endereço de Broadcast: {broadcast}"),
            ft.Text(f"Quantidade de Hosts Válidos: {qtd_hosts}"),
            ft.Text(f"Primeiro Host Válido: {primeiro_host}"),
            ft.Text(f"Último Host Válido: {ultimo_host}"),
            ft.Divider(),
            ft.Text("Sub-redes /28 geradas:", weight=ft.FontWeight.BOLD),
            ft.Row([
                ft.Column(col1_texts, scroll="auto", width=180),
                ft.Column(col2_texts, scroll="auto", width=180),
            ], spacing=20)
        ])

        page.update()

    # Botão para copiar texto
    def copiar(e):
        # Copia o texto bruto (vamos gerar um texto plano baseado no conteúdo)
        ip = ip_input.value.strip()
        mask = mask_dropdown.value
        try:
            rede = ipaddress.IPv4Network(f"{ip}/{mask}", strict=False)
            endereco_rede = str(rede.network_address)
            broadcast = str(rede.broadcast_address)
            hosts = list(rede.hosts())
            qtd_hosts = len(hosts)
            primeiro_host = str(hosts[0]) if hosts else "N/A"
            ultimo_host = str(hosts[-1]) if hosts else "N/A"
            subnets_list = []
            try:
                subnets = list(rede.subnets(new_prefix=28))
                for s in subnets:
                    subnets_list.append(str(s))
            except Exception:
                subnets_list = ["Não foi possível gerar sub-redes /28 para esta rede."]
            texto_copia = (
                f"Endereço de Rede: {endereco_rede}/{mask}\n"
                f"Endereço de Broadcast: {broadcast}\n"
                f"Quantidade de Hosts Válidos: {qtd_hosts}\n"
                f"Primeiro Host Válido: {primeiro_host}\n"
                f"Último Host Válido: {ultimo_host}\n\n"
                "Sub-redes /28 geradas:\n" +
                ("\n".join(subnets_list) if subnets_list else "Nenhuma")
            )
        except Exception:
            texto_copia = "Sem dados para copiar."
        
        page.set_clipboard(texto_copia)
        page.snack_bar = ft.SnackBar(ft.Text("Copiado para a área de transferência!"))
        page.snack_bar.open = True
        page.update()

    # Botão limpar
    def limpar(e):
        ip_input.value = ""
        mask_dropdown.value = "24"
        class_dropdown.value = None
        resultado.content = ft.Text("")
        page.update()

    # Botões
    calcular_btn = ft.ElevatedButton(text="Calcular", on_click=calcular)
    copiar_btn = ft.ElevatedButton(text="Copiar Resultado", on_click=copiar)
    limpar_btn = ft.ElevatedButton(text="Limpar", on_click=limpar)
    theme_switch = ft.Switch(label="Tema escuro", on_change=toggle_theme)

    # Layout
    page.add(
        ft.Text("Calculadora de IP", size=26, weight=ft.FontWeight.BOLD),
        class_dropdown,
        ip_input,
        mask_dropdown,
        ft.Row([calcular_btn, copiar_btn, limpar_btn], spacing=10),
        ft.Divider(),
        resultado,
        ft.Divider(),
        theme_switch
    )

if __name__ == "__main__":
    
    ft.app(target=main, view=ft.AppView.WEB_BROWSER)