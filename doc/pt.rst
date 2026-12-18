Spatial Risk
============
*Mapeie onde um evento como o desmatamento, a degradação florestal ou o fogo tem mais chance de acontecer, a partir dos eventos passados e de seus vetores*

.. labels-ok: Apps; Map; Source Code; Documentation; Report Bug; Logger

**Spatial Risk** é um aplicativo do SEPAL para mapear o risco de um evento em uma área de interesse (AOI). O evento é qualquer mudança fornecida como um mapa de onde ela aconteceu: na maioria das vezes o desmatamento, mas também a degradação florestal, a exploração seletiva de madeira ou o fogo. O aplicativo:

-   reúne as camadas que explicam o evento (cobertura florestal em várias datas, área queimada, elevação, estradas, áreas protegidas e outras) a partir do Google Earth Engine (GEE) ou dos seus próprios arquivos;
-   alinha essas camadas em uma única grade e deriva delas camadas de mudança florestal e de distância;
-   sorteia pontos amostrais e treina modelos estatísticos e de aprendizado de máquina com os eventos passados;
-   prediz, com cada modelo, um mapa de risco para toda a AOI; e
-   pontua os mapas de risco em relação aos eventos observados em um período posterior, para que os modelos possam ser comparados.

Uma ferramenta separada aloca uma quantidade esperada de desmatamento a uma área de projeto a partir de um mapa de risco. Os rasters, os pontos amostrais, os modelos, os mapas de risco e as tabelas de avaliação são salvos como arquivos na sua pasta pessoal do SEPAL.

Este artigo é destinado a analistas de monitoramento florestal e de REDD+ (redução das emissões por desmatamento e degradação florestal), e a qualquer pessoa que mapeie o risco de um evento na paisagem, que usam o SEPAL. Ele descreve cada parte do aplicativo, na ordem de uso. A maioria dos exemplos trata do desmatamento, o evento para o qual o método foi concebido; `Eventos diferentes do desmatamento <risk-background-events_>`_ explica o que muda para os demais.

O aplicativo é o sucessor do `plugin deforisk para QGIS <https://deforisk-qgis-plugin.org/>`_ e traz a mesma abordagem para o SEPAL, onde a preparação dos dados e os modelos são executados na sua sessão do SEPAL.

.. _risk-workflow:

Visão geral do fluxo de trabalho
--------------------------------

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/workflow.gif
    :alt: Nove etapas se desbloqueiam uma após a outra à medida que cada uma passa a sua saída para a seguinte; a amostragem alimenta o treino apenas para os modelos estatísticos; a inferência também desbloqueia a ferramenta de alocação; um arco volta para a etapa de variáveis

O painel **Fluxo de trabalho** contém nove etapas, usadas de cima para baixo. Uma etapa fica bloqueada até que a etapa anterior tenha produzido o que ela precisa. As outras partes do aplicativo são abertas pela barra lateral esquerda (consulte `A janela do aplicativo <risk-window_>`_).

.. list-table::
    :header-rows: 1
    :widths: 22 46 32

    *   -   Parte
        -   Finalidade
        -   Disponível quando
    *   -   `Projeto <risk-project_>`_
        -   Crie, salve, abra, renomeie ou exclua um projeto, a pasta que guarda todo o seu trabalho.
        -   Sempre
    *   -   1. `Área de interesse <risk-aoi_>`_
        -   Selecione a área a analisar. Todas as etapas seguintes são recortadas por ela.
        -   Sempre
    *   -   2. `Variáveis <risk-variables_>`_
        -   Adicione as camadas de entrada dos modelos de risco.
        -   Uma AOI está selecionada
    *   -   3. `Harmonização <risk-harmonization_>`_
        -   Defina o raster de referência e a projeção e, em seguida, alinhe todas as variáveis nessa grade.
        -   O projeto tem pelo menos uma variável
    *   -   4. `Camadas derivadas <risk-derived_>`_
        -   Crie novas camadas a partir das harmonizadas: a mudança entre dois anos (por exemplo, a perda florestal) e camadas de borda e de distância.
        -   Pelo menos uma variável está harmonizada
    *   -   5. `Conjunto de dados <risk-dataset_>`_
        -   Agrupe as camadas com as quais um modelo aprende: um alvo, o evento, e suas variáveis preditoras.
        -   Pelo menos uma variável está harmonizada
    *   -   6. `Amostragem <risk-sampling_>`_
        -   Sorteie conjuntos nomeados de pontos amostrais a partir de um raster.
        -   Pelo menos uma variável raster está harmonizada
    *   -   7. `Treinar <risk-train_>`_
        -   Escolha um modelo, defina seus parâmetros e treine-o.
        -   O projeto tem um conjunto de dados
    *   -   8. `Inferência <risk-inference_>`_
        -   Execute um modelo treinado sobre um conjunto de dados para produzir um mapa de risco, ou importe um mapa de risco.
        -   O projeto tem um modelo
    *   -   9. `Avaliação <risk-evaluation_>`_
        -   Pontue os mapas de risco em relação a uma camada de eventos observados.
        -   O projeto tem uma predição
    *   -   `Resumo do projeto <risk-summary_>`_
        -   Listas somente leitura de tudo o que o projeto aberto contém.
        -   Um projeto está aberto
    *   -   `Ferramentas <risk-tools_>`_
        -   Ferramentas fora do fluxo principal: `Alocação de desmatamento <risk-allocation_>`_.
        -   Um projeto está aberto

As etapas são espaços de trabalho, não um assistente de sentido único: volte a qualquer etapa desbloqueada, a qualquer momento, para adicionar uma variável, um conjunto de dados ou um modelo.

.. _risk-setup:

Preparação
----------

Requisitos:

-   uma conta do SEPAL; e
-   uma conta do GEE conectada ao SEPAL. O aplicativo a usa para consultar os limites administrativos e para baixar camadas.

Para iniciar o aplicativo, abra o menu **Apps** do SEPAL, procure o aplicativo e selecione-o. O aplicativo é executado na sua sessão do SEPAL e guarda os seus projetos na sua pasta pessoal do SEPAL, em ``module_results/spatial_risk_module/``.

.. note::

    A inicialização pode levar vários minutos.

.. _risk-window:

A janela do aplicativo
^^^^^^^^^^^^^^^^^^^^^^

.. shot: intro-window | The whole app window with the demo project martinique open and the Project dialog closed: the collapsed rail on the left, the map framed on Martinique with one harmonized layer and its legend at the bottom centre, the Workflow panel on the right on step 3 / 9 Harmonization, and the task log button in the lower-right corner. No crop.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/intro-window.png
    :alt: A janela do aplicativo: a barra lateral à esquerda, o mapa no centro e o painel Fluxo de trabalho à direita

O mapa ocupa toda a janela. Uma barra estreita de ícones desce pelo lado esquerdo, e o painel **Fluxo de trabalho** fica no lado direito. Quando o aplicativo inicia, a caixa de diálogo `Projeto <risk-project_>`_ é aberta sobre o mapa.

A barra lateral esquerda
""""""""""""""""""""""""

Para usar a barra lateral:

-   Passe o cursor sobre um ícone para ver o nome dele.
-   Selecione a seta na borda da barra para expandi-la e mostrar os nomes. A barra expandida mostra o nome do aplicativo no topo, seguido de um ponto ("Spatial Risk ●") enquanto o projeto aberto tiver alterações não salvas.
-   Selecione o alfinete no topo da barra expandida para mantê-la expandida. Uma barra expandida que não está fixada volta a se recolher quando você seleciona um ponto do mapa.

De cima para baixo, a barra contém:

-   **Map**: mostra o mapa sem nenhuma caixa de diálogo por cima;
-   **Projeto**: abre a caixa de diálogo `Projeto <risk-project_>`_;
-   **Resumo do projeto**: abre a caixa de diálogo `Resumo do projeto <risk-summary_>`_; e
-   **Ferramentas**: abre a caixa de diálogo `Ferramentas <risk-tools_>`_.

Cada caixa de diálogo é fechada com o X no canto superior direito.

.. note::

    Enquanto uma dessas caixas de diálogo está aberta, a barra lateral não responde. Feche a caixa de diálogo primeiro.

Na parte inferior da barra há três links para o repositório do aplicativo no GitHub (**Source Code**, **Documentation** e **Report Bug**) e, depois, dois botões:

-   O botão de tema alterna, a cada seleção, entre o tema escuro (ícone de lua), o tema claro (ícone de sol) e um tema automático que segue a configuração do seu sistema. O navegador memoriza o tema para a próxima sessão.
-   O seletor de idioma muda o idioma do aplicativo: inglês, espanhol, francês ou português. Os rótulos mudam imediatamente, inclusive as legendas que já estão no mapa.

Em uma janela de navegador com menos de 960 pixels de largura, a barra lateral vira uma barra no topo da janela, o painel **Fluxo de trabalho** se encaixa na parte inferior, e o indicador de tarefas descrito em `Mensagens e tarefas <risk-window-feedback_>`_ fica oculto.

O painel Fluxo de trabalho
""""""""""""""""""""""""""

.. shot: intro-workflow-header | The top of the Workflow panel for the demo project on the Harmonization step: the strip of nine segments (all nine filled, the third with a ring), then the row with the left arrow, the badge "3 / 9", the name Harmonization, the count chip "17 rasters", the caret and the right arrow. Crop to the header.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/intro-workflow-header.png
    :alt: O cabeçalho do painel Fluxo de trabalho, com a faixa de segmentos das etapas e a linha de título

O painel **Fluxo de trabalho** mostra uma etapa por vez. Feche-o com o X do cabeçalho e abra-o de novo com a aba na borda direita da janela.

O cabeçalho do painel tem duas linhas.

A primeira linha é uma faixa de nove segmentos, um por etapa:

-   um segmento preenchido é uma etapa que já tem resultados;
-   um segmento cinza liso é uma etapa desbloqueada, mas ainda vazia;
-   um segmento listrado é uma etapa bloqueada; e
-   um anel marca a etapa exibida na tela.

Passe o cursor sobre um segmento para ler o nome da etapa e o que ela contém (por exemplo, "Variáveis · 4 variáveis") ou, no caso de uma etapa bloqueada, o que está faltando. Selecione um segmento para abrir a etapa correspondente. Um segmento bloqueado não faz nada.

A segunda linha mostra:

-   um selo com a posição da etapa (por exemplo, "3 / 9");
-   o nome da etapa;
-   um chip com o que a etapa contém: o nome da AOI em **Área de interesse**, uma contagem nas demais etapas (por exemplo, "4 variáveis", "5 rasters", "2 saídas", "1 conjunto de dados", "2 desenhos amostrais", "3 modelos", "3 predições", "1 avaliação") ou "nada ainda"; e
-   uma seta de cada lado, para ir à etapa anterior ou à seguinte. As setas pulam as etapas bloqueadas.

Selecione o nome para abrir a lista das nove etapas. Cada etapa desbloqueada mostra seu número e o que ela contém. Uma etapa bloqueada mostra um cadeado e o motivo, e não pode ser selecionada:

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Etapa
        -   Motivo exibido enquanto ela está bloqueada
    *   -   **Variáveis**
        -   "Selecione primeiro uma área de interesse"
    *   -   **Harmonização**
        -   "Adicione primeiro pelo menos uma variável"
    *   -   **Camadas derivadas**
        -   "Harmonize primeiro as variáveis"
    *   -   **Conjunto de dados**
        -   "Harmonize primeiro as variáveis"
    *   -   **Amostragem**
        -   "Harmonize primeiro pelo menos uma variável raster"
    *   -   **Treinar**
        -   "Crie primeiro um conjunto de dados"
    *   -   **Inferência**
        -   "Treine primeiro um modelo"
    *   -   **Avaliação**
        -   "Execute a inferência para criar predições"

O mapa
""""""

O mapa mostra a AOI do projeto aberto e todas as camadas que você adiciona a partir de uma etapa: variáveis, camadas harmonizadas e derivadas, pontos amostrais, mapas de risco e mapas de densidade de desmatamento. Abrir ou criar outro projeto remove as camadas do anterior e enquadra a nova AOI.

O controle de camadas do mapa lista essas camadas e dois mapas base: um mapa base CartoDB claro ou escuro, que acompanha o tema, e o Google Satellite. Depois de uma mudança de tema, o mapa base volta a ser o CartoDB.

Uma legenda flutua na parte inferior central do mapa assim que há nele uma camada com legenda. Quando há várias dessas camadas no mapa, a legenda tem um seletor para escolher a camada que ela descreve. Por padrão, ela mostra a camada mais recente. Selecione a seta da legenda para recolhê-la ou expandi-la.

.. _risk-window-feedback:

Mensagens e tarefas
"""""""""""""""""""

O aplicativo informa o que está fazendo em dois lugares.

As *mensagens* aparecem no canto superior direito:

-   Uma mensagem de confirmação, de informação ou de atenção desaparece depois de três segundos, ou quando você a seleciona.
-   Uma mensagem de erro permanece até você selecioná-la, para que possa ser lida.
-   Uma mensagem repetida várias vezes seguidas é mostrada uma única vez, com um contador (por exemplo, "(x2)").

As *tarefas* são as operações demoradas: downloads, harmonização, amostragem, treinamento, inferência, avaliação e alocação. Elas são executadas em segundo plano, de modo que o restante do aplicativo continua utilizável. Enquanto uma tarefa é executada, um indicador no canto inferior direito mostra o título dela e a sua etapa mais recente. Os títulos das tarefas são:

.. list-table::
    :header-rows: 1
    :widths: 55 45

    *   -   Título
        -   Iniciada em
    *   -   "Baixando camadas do GEE", "Baixando a camada (i)/(n): '(nome)'", "Baixando a camada '(nome)'"
        -   `Variáveis <risk-variables_>`_ e `Harmonização <risk-harmonization_>`_
    *   -   "Harmonizando variáveis", "Harmonizando (nome)"
        -   `Harmonização <risk-harmonization_>`_
    *   -   "Gerando a camada de mudança (operação)", "Aplicando (operação) a '(nome)'"
        -   `Camadas derivadas <risk-derived_>`_
    *   -   "Gerando a amostra '(nome)'"
        -   `Amostragem <risk-sampling_>`_
    *   -   "Treinando o modelo '(nome)'"
        -   `Treinar <risk-train_>`_
    *   -   "Predizendo: (modelo) em (conjunto de dados)", "Importando a predição '(nome)'"
        -   `Inferência <risk-inference_>`_
    *   -   "Avaliando predições ((referência))"
        -   `Avaliação <risk-evaluation_>`_
    *   -   "Alocando o desmatamento de '(nome)'"
        -   `Alocação de desmatamento <risk-allocation_>`_

Durante um download, o indicador alterna entre a camada e os blocos dela (por exemplo, "'(nome)' — bloco 3/12"), ou mostra "'(nome)' — na fila, aguardando o término de outro download".

.. shot: intro-task-log | The lower-right corner of the window with the Logger panel open during a harmonization of the demo project: the header "Logger" with its cross, and timestamped lines START Harmonizing variables, several STEP lines and one DONE line. Crop to the panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/intro-task-log.png
    :alt: O painel Logger com as linhas de uma tarefa de harmonização

Para ler o histórico da sessão, selecione o botão de relógio ao lado do indicador. O painel **Logger** lista todas as tarefas, com o horário de cada linha:

-   "START": a tarefa começou;
-   "STEP": uma etapa da tarefa;
-   "DONE": a tarefa terminou;
-   "FAIL": a tarefa falhou, com o erro; e
-   "CNCL": a tarefa foi cancelada.

Antes da primeira tarefa, o painel mostra "No activity yet." Feche-o com o X.

Uma tarefa que falha também mostra uma mensagem de erro, e a linha dela na lista da etapa recebe o status "falhou", com os detalhes.

.. _risk-project:

Projeto
-------

Todo o trabalho acontece dentro de um *projeto*: uma AOI, suas variáveis, conjuntos de dados, desenhos amostrais, modelos, predições e avaliações. Um projeto é uma pasta na sua pasta pessoal do SEPAL.

Use a caixa de diálogo **Projeto** para criar, salvar, abrir, renomear e excluir projetos. Ela é aberta automaticamente quando o aplicativo inicia. Depois disso, selecione **Projeto** na barra lateral esquerda.

.. important::

    O aplicativo não salva o projeto automaticamente a cada alteração. Uma tarefa em segundo plano grava o arquivo do projeto ao terminar, mas as configurações que você altera nesse intervalo só são mantidas quando você seleciona **Salvar**. Salve antes de fechar a aba do navegador ou de abrir outro projeto.

Quando nenhum projeto está aberto
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: intro-project-continue | The Project dialog right after the app starts, with saved projects and none open: the tinted card "Continue where you left off" with the name martinique, the Continue button and "modified 2 hr ago", then the buttons New project and "Manage projects… (1)". Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/intro-project-continue.png
    :alt: A caixa de diálogo Projeto sem projeto aberto, propondo continuar o último projeto

Quando há projetos salvos, a caixa de diálogo propõe o que foi alterado por último, em um cartão intitulado **Continuar de onde você parou**, com o nome dele e quando foi alterado (por exemplo, "modificado há 2 h"). Selecione **Continuar** para abri-lo.

Quando não há projeto salvo, a caixa de diálogo mostra **Nenhum projeto aberto** e "Crie um projeto e defina a sua área de interesse na aba Área de interesse — ou abra um projeto salvo."

Abaixo há dois botões:

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Botão
        -   Descrição
    *   -   **Novo projeto**
        -   Pede um nome e cria um projeto vazio (consulte `Criar um projeto <risk-project-create_>`_).
    *   -   **Gerenciar projetos… (3)**
        -   Lista os projetos salvos, para abrir, renomear ou excluir um deles (consulte `Abrir, renomear e excluir projetos <risk-project-manage_>`_). O rótulo indica quantos são. Quando não há projeto salvo, o botão mostra **Nenhum projeto salvo ainda** e fica desativado.

.. tip::

    Não é obrigatório criar um projeto primeiro. Vá direto à etapa `Área de interesse <risk-aoi_>`_ e selecione uma área: o aplicativo cria um projeto com o nome da área e a data de hoje (por exemplo, ``Martinique_20261126``). Se esse nome já estiver em uso, ele acrescenta ``_2``, ``_3`` e assim por diante.

Quando um projeto está aberto
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: intro-project-open | The Project dialog with the demo project open and saved: the tinted card with martinique in bold, the "saved" chip and the pencil icon, the line "10 raw · 17 harmonized · 5 models", the line "saved 5 min ago", then the buttons New, Manage and Save. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/intro-project-open.png
    :alt: A caixa de diálogo Projeto com um projeto aberto

A caixa de diálogo mostra um cartão com:

-   o nome do projeto;
-   um chip: **salvo** quando nada mudou desde o último salvamento ou desde que o projeto foi aberto, ou **não salvo**, em laranja, assim que algo muda;
-   um ícone de lápis, para renomear o projeto;
-   o número de variáveis e de modelos (por exemplo, "9 brutas · 12 harmonizadas · 3 modelos"); e
-   quando o projeto foi salvo pela última vez (por exemplo, "salvo há 5 min"), ou "nunca salvo".

Abaixo do cartão há três botões: **Novo** cria outro projeto, **Gerenciar** abre a lista de projetos salvos e **Salvar** salva o projeto aberto.

O chip **não salvo** também aparece na caixa de diálogo **Resumo do projeto**, e um ponto segue o nome do aplicativo no topo da barra lateral expandida ("Spatial Risk ●").

.. _risk-project-create:

Criar um projeto
^^^^^^^^^^^^^^^^

.. shot: intro-project-new | The "New Project" form open over the Project dialog, with martinique typed in the Project name field and the Create button enabled. Crop to the form.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/intro-project-new.png
    :alt: O formulário Novo projeto com um nome de projeto digitado

Para criar um projeto:

1.  Selecione **Novo projeto** (ou **Novo** quando um projeto está aberto).
2.  Se o projeto aberto tiver alterações não salvas, a caixa de diálogo **Descartar alterações não salvas?** é aberta. Selecione **Cancelar** para voltar e salvar, ou **Descartar e criar** para continuar sem salvar.
3.  Digite um nome no campo **Nome do projeto** do formulário **Novo projeto**.
4.  Selecione **Criar** (ou pressione Enter).

O nome aceita somente letras, números, espaços, hifens (``-``) e sublinhados (``_``). Os espaços no início e no fim são removidos. O nome não pode ficar vazio e deve ser diferente do de todos os projetos salvos. Ele é verificado enquanto você digita:

-   "Use apenas letras, números, espaços, hifens e sublinhados": remova os outros caracteres.
-   "Já existe um projeto chamado '(nome)'.": escolha outro nome, ou selecione **Carregar esse projeto** para abrir **Gerenciar projetos** com esse projeto selecionado.

O aplicativo confirma com "Projeto '(nome)' criado.", a caixa de diálogo é fechada e o mapa é limpo. O novo projeto está vazio e marcado como **não salvo**: ele é gravado na sua pasta pessoal do SEPAL na primeira vez que você seleciona **Salvar**, ou quando a primeira tarefa dele termina. Comece pela etapa `Área de interesse <risk-aoi_>`_.

.. _risk-project-save:

Salvar um projeto
^^^^^^^^^^^^^^^^^

Para salvar o projeto aberto, selecione **Projeto** na barra lateral esquerda e, em seguida, **Salvar**.

O aplicativo salva o arquivo do projeto junto com a AOI e confirma com "Salvo em (caminho do arquivo do projeto)". Dois lembretes podem vir depois do caminho:

-   "(observação: ainda sem variáveis)": o projeto não tem nenhuma variável; ou
-   "(observação: ainda sem raster de referência definido)": o projeto tem variáveis, mas não tem raster de referência (consulte `Harmonização <risk-harmonization_>`_).

O chip passa então a mostrar **salvo**.

Quando um projeto que nunca foi salvo nesta sessão tem o nome de um projeto que já existe na sua pasta pessoal do SEPAL, a caixa de diálogo **Sobrescrever o projeto existente?** pergunta "Já existe um projeto salvo chamado '(nome)'. Sobrescrevê-lo?". Selecione **Sobrescrever** para substituir o arquivo do projeto salvo, ou **Cancelar** para mantê-lo.

.. _risk-project-manage:

Abrir, renomear e excluir projetos
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: intro-project-manage | The "Manage projects" dialog with the one saved project of the demo, martinique, selected and carrying the outlined "open" chip, its row showing the chips ("10 raw", "17 harmonized", "5 models", "9 predictions"), "modified 5 min ago", and on the right its size, a pencil and a red bin; the Search projects field empty; Cancel and Load at the bottom. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/intro-project-manage.png
    :alt: A caixa de diálogo Gerenciar projetos com três projetos salvos

**Gerenciar projetos** lista todos os projetos salvos, em ordem alfabética, com:

-   um chip **aberto** no projeto que está aberto no momento;
-   chips com o número de variáveis de origem ("9 brutas"), de camadas harmonizadas e derivadas ("12 harmonizadas"), de modelos ("3 modelos (2 treinados)") e de predições ("3 predições"). O chip de modelos fica colorido quando pelo menos um modelo está treinado, e o de predições quando há pelo menos uma predição;
-   quando ele foi alterado pela última vez (por exemplo, "modificado há 2 dias");
-   o tamanho dele em disco, medido quando a caixa de diálogo é aberta ("…" até ser conhecido); e
-   um ícone de lápis e um ícone de lixeira vermelha.

Um projeto cujo arquivo não pode ser lido mostra o motivo, ou "arquivo de projeto ilegível", no lugar dos chips. Ele não pode ser aberto, mas pode ser excluído.

Quando não há projeto salvo, a caixa de diálogo mostra "Nenhum projeto salvo encontrado."

Para abrir um projeto:

1.  Digite um texto no campo **Buscar projetos** para manter apenas os projetos cujo nome o contém, em maiúsculas ou minúsculas. Quando nenhum o contém, a lista mostra "Nenhum projeto corresponde a '(texto)'."
2.  Selecione um projeto.
3.  Selecione **Carregar** (ou pressione Enter).

O aplicativo confirma com "Projeto '(nome)' carregado.", fecha a caixa de diálogo, enquadra a AOI no mapa e desbloqueia as etapas que o projeto já alcançou.

.. attention::

    Abrir um projeto, com **Carregar** ou **Continuar**, substitui o projeto aberto sem perguntar. As alterações não salvas do projeto aberto são perdidas: selecione **Salvar** antes.

Para renomear um projeto:

1.  Selecione o ícone de lápis na linha dele, ou ao lado do nome do projeto aberto.
2.  Digite o novo nome no campo **Nome do projeto**. Ele segue as mesmas regras do nome de um projeto novo.
3.  Selecione **Renomear** (ou pressione Enter). O botão fica desativado enquanto o nome não é válido ou não foi alterado.

O aplicativo renomeia a pasta do projeto e o arquivo do projeto, e confirma com "Projeto '(nome antigo)' renomeado para '(nome novo)'." Quando o projeto renomeado é o que está aberto, o aplicativo o abre de novo a partir dos arquivos salvos, e é por isso que ele precisa ser salvo antes.

Para excluir um projeto:

1.  Selecione o ícone de lixeira vermelha na linha dele. A caixa de diálogo **Excluir projeto?** informa o tamanho da pasta do projeto.
2.  Digite o nome do projeto no campo de confirmação, exatamente, com as mesmas maiúsculas e minúsculas.
3.  Selecione **Excluir** (ou pressione Enter).

O aplicativo confirma com "Projeto '(nome)' excluído." e **Gerenciar projetos** continua aberto.

.. attention::

    A exclusão remove toda a pasta do projeto: rasters, amostras, modelos treinados e predições. Ela não pode ser desfeita.

    Excluir o projeto aberto o fecha primeiro, e as alterações não salvas dele são perdidas. A caixa de diálogo avisa: "Este projeto está aberto no momento. Ele será fechado e as alterações não salvas serão perdidas."

Onde ficam os arquivos
^^^^^^^^^^^^^^^^^^^^^^

Cada projeto é uma pasta com o nome do projeto, em ``module_results/spatial_risk_module/``, na sua pasta pessoal do SEPAL:

.. list-table::
    :header-rows: 1
    :widths: 35 65

    *   -   Dentro da pasta do projeto
        -   Conteúdo
    *   -   ``<project name>_project.json``
        -   O arquivo do projeto: a lista de variáveis, conjuntos de dados, desenhos amostrais, modelos, predições e avaliações, e as configurações deles. Uma pasta sem esse arquivo não é listada como projeto.
    *   -   ``aoi.geojson``
        -   O contorno da AOI.
    *   -   ``data_raw/``
        -   As camadas de origem baixadas ou preparadas na etapa `Variáveis <risk-variables_>`_.
    *   -   ``data/``
        -   Os rasters harmonizados e derivados, todos na grade do projeto.
    *   -   ``samples/``
        -   Os desenhos amostrais.
    *   -   ``allocation/``
        -   Uma pasta por execução da ferramenta `Alocação de desmatamento <risk-allocation_>`_.

As outras pastas guardam os modelos, os mapas de risco e os resultados das avaliações. O capítulo de cada etapa informa o que ela grava.

.. note::

    Não mova, renomeie nem edite esses arquivos enquanto o aplicativo estiver em execução. Use o ícone de lápis para renomear um projeto: o arquivo do projeto guarda o caminho completo de cada camada, e o aplicativo atualiza todos eles.

Mensagens comuns
^^^^^^^^^^^^^^^^

"Nenhum projeto para salvar. Crie ou carregue um projeto primeiro."
    **Salvar** foi selecionado sem nenhum projeto aberto. Crie um projeto, ou abra um, antes.

"Salve o projeto antes de renomeá-lo."
    O projeto aberto tem alterações não salvas ou nunca foi salvo. Selecione **Salvar** e, em seguida, selecione de novo o ícone de lápis.

"Uma tarefa em segundo plano ainda está gravando neste projeto. Aguarde ela terminar antes de renomear."
    Um download, uma harmonização, um treinamento ou outra tarefa deste projeto ainda está em execução. Aguarde o término (acompanhe pelo indicador de tarefas) e então renomeie.

"Uma tarefa em segundo plano ainda está gravando neste projeto. Aguarde ela terminar antes de excluir."
    O mesmo, para uma exclusão. O campo de confirmação fica oculto até a tarefa terminar: selecione **Cancelar**, aguarde e selecione de novo o ícone de lixeira vermelha.

"Uma tarefa em segundo plano ainda está gravando neste projeto. Aguarde ela terminar antes de carregá-lo de novo."
    O projeto que você está abrindo ainda tem uma tarefa em execução, iniciada antes de você sair dele. Aguarde o término da tarefa e selecione **Carregar** de novo.

"Algumas camadas na nuvem não puderam ser reconstruídas e não aparecem na lista: (nomes). Elas continuam salvas no projeto; carregue-o de novo quando o Earth Engine estiver acessível."
    O projeto foi aberto, mas as camadas do GEE listadas, que ainda não tinham sido baixadas, não puderam ser preparadas de novo. Verifique a sua conexão com o GEE e abra o projeto de novo com **Gerenciar** e **Carregar**. Nada é perdido.

.. _risk-summary:

Resumo do projeto
-----------------

.. shot: intro-summary-models | The Project Summary dialog for the demo project on the Trained models tab: the header with martinique, the "saved" chip and the line "AOI: Martinique — years: 2001, 2010, 2020 — 10 raw · 17 processed · …", the seven tabs, and the table "Models (5)" with its line "5 model(s) · 5 trained" and the columns Name, Type, Year, Samples, Deviance, Params. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/intro-summary-models.png
    :alt: A caixa de diálogo Resumo do projeto na aba Modelos treinados

A caixa de diálogo **Resumo do projeto** reúne, em um só lugar, tudo o que o projeto aberto contém. Ela é somente leitura: nada pode ser executado, editado ou excluído a partir dela. Use-a para conferir um projeto antes de treinar ou de elaborar um relatório, e vá à etapa correspondente para alterar algo.

Para abri-la, selecione **Resumo do projeto** na barra lateral esquerda. Sem projeto aberto, ela mostra "Nenhum projeto aberto. Crie ou carregue um projeto primeiro."

O cabeçalho mostra:

-   o nome do projeto e o chip **salvo** ou **não salvo**; e
-   uma linha com o nome da AOI, os anos encontrados nas camadas do projeto e o número de variáveis brutas, camadas processadas, conjuntos de dados, amostras, modelos, predições e avaliações.

Abaixo há sete abas. Cada uma contém uma tabela, com o título seguido do número de linhas, uma linha de totais e, quando está vazia, uma mensagem curta. Um valor não definido é mostrado como "—". Passe o cursor sobre uma célula cortada para lê-la por inteiro.

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Aba
        -   Tabela
    *   -   **Variáveis brutas**
        -   **Variáveis de origem**: as camadas adicionadas na etapa `Variáveis <risk-variables_>`_. Totais: o número de camadas, e quantas são vetoriais e quantas são raster. Colunas:

            -   **Nome**, com um chip **ref** no raster de referência;
            -   **Tipo**: vetor ou raster;
            -   **Tipo de raster**; e
            -   **Ano**.

            Vazia: "Nenhuma variável bruta ainda."
    *   -   **Variáveis harmonizadas**
        -   **Variáveis derivadas**: as camadas na grade do projeto, tanto as criadas na etapa `Harmonização <risk-harmonization_>`_ quanto as criadas na etapa `Camadas derivadas <risk-derived_>`_. Totais: como acima. Colunas:

            -   **Nome**;
            -   **Derivada de**: a variável de origem cujo nome é o início do nome da camada, ou "—";
            -   **Tipo de raster**; e
            -   **Ano**.

            Vazia: "Nenhuma variável harmonizada ainda."
    *   -   **Conjuntos de dados**
        -   **Conjuntos de dados**: os conjuntos de dados da etapa `Conjunto de dados <risk-dataset_>`_. Totais: o número de conjuntos de dados. Colunas:

            -   **Nome**;
            -   **Alvo**: a camada a predizer;
            -   **Vars**: o número de variáveis preditoras; e
            -   **Ano**.

            Vazia: "Nenhum conjunto de dados registrado ainda."
    *   -   **Amostras**
        -   **Desenhos amostrais**: os conjuntos de pontos da etapa `Amostragem <risk-sampling_>`_. Totais: o número de desenhos e de pontos. Colunas:

            -   **Nome**;
            -   **Estratégia**, seguida da alocação quando o desenho tem uma;
            -   **Pontos (por classe)**: o número de pontos e, em um desenho estratificado, o número por classe (as dez primeiras classes e depois, por exemplo, "+2 outros"); e
            -   **Semente**.

            Vazia: "Nenhum desenho amostral gerado ainda."
    *   -   **Modelos treinados**
        -   **Modelos**: os modelos da etapa `Treinar <risk-train_>`_. Totais: o número de modelos, e quantos estão treinados. Colunas:

            -   **Nome**, com uma marca de seleção verde depois que o modelo é treinado;
            -   **Tipo**;
            -   **Ano**;
            -   **Amostras**: o número de pontos amostrais usados;
            -   **Deviance**, arredondada para três casas decimais; e
            -   **Parâmetros**: os parâmetros do modelo.

            Vazia: "Nenhum modelo treinado ainda."
    *   -   **Predições**
        -   **Predições**: os mapas de risco da etapa `Inferência <risk-inference_>`_. Totais: o número de predições, e quantas estão ativas. Colunas:

            -   **Modelo**;
            -   **Conjunto de dados**;
            -   **Ano**;
            -   **Janela**; e
            -   **Ativa**: uma marca de seleção, ou "—".

            Vazia: "Nenhuma predição gerada ainda."
    *   -   **Avaliações**
        -   **Avaliações**: as execuções salvas da etapa `Avaliação <risk-evaluation_>`_. Totais: o número de avaliações. Colunas:

            -   **Nome**;
            -   **# Pred**: o número de predições comparadas;
            -   **Tamanhos de célula**;
            -   **Métricas**: as métricas escolhidas, ou "all"; e
            -   **Criado**.

            Vazia: "Nenhuma avaliação salva ainda."

As tabelas acompanham o projeto: uma camada, um modelo ou uma predição aparece na aba correspondente assim que a etapa a cria.

.. _risk-aoi:

Área de interesse
-----------------

.. labels-ok: AOI selection method; Administrative definitions; Custom geometries; Country/Province; Admin level 1; Admin level 2; Vector file; Drawn shapes; Point file; GEE Asset name; Select an AOI name; Select an asset; Select AOI; Table file; column; value; id; latitude; longitude

A área de interesse (AOI) é a área para a qual o projeto mapeia o risco. Toda variável predefinida é recortada por ela ao ser obtida do Google Earth Engine (GEE), e todas as etapas seguintes trabalham dentro dela.

Abra a etapa **Área de interesse**, a primeira etapa do painel **Fluxo de trabalho**. A etapa está sempre disponível, mesmo sem projeto aberto. Depois que uma área é selecionada, o cabeçalho da etapa mostra o nome da área.

.. shot: aoi-admin | The Area of Interest step with AOI selection method = Country/Province, Country/Province = Martinique, after Select AOI: the Martinique outline drawn on the map, zoomed to it. Crop to the Workflow panel plus the map.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/aoi-admin.png
    :alt: Martinica selecionada como área administrativa e desenhada no mapa

Selecionar a área
^^^^^^^^^^^^^^^^^

Para selecionar a AOI:

1.  Escolha um método no menu suspenso **AOI selection method**.
2.  Preencha os campos do método.
3.  Selecione **Select AOI** (ou pressione a tecla Enter). O botão fica desativado até que os campos estejam completos.

O aplicativo confirma com "The AOI has been selected".

.. shot: aoi-methods | The Area of Interest step with the AOI selection method dropdown open, showing the two groups (Administrative definitions, Custom geometries) and the seven methods. Crop to the Workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/aoi-methods.png
    :alt: Os métodos de seleção da AOI, em dois grupos

O menu suspenso lista os métodos em dois grupos, **Administrative definitions** e **Custom geometries**:

.. list-table::
    :header-rows: 1
    :widths: 20 45 35

    *   -   Método
        -   Campos
        -   Observações
    *   -   **Country/Province**
        -   **Country/Province**: um país.
        -   Os limites são os da edição de 2024 das Global Administrative Unit Layers (GAUL) da Organização das Nações Unidas para a Alimentação e a Agricultura (FAO), lidos do GEE.
    *   -   **Admin level 1**
        -   **Country/Province** e depois **Admin level 1**: uma unidade de primeiro nível (uma região, um estado ou um departamento).
        -   Cada lista é preenchida depois que o nível acima é escolhido.
    *   -   **Admin level 2**
        -   **Country/Province**, **Admin level 1** e depois **Admin level 2**: uma unidade de segundo nível (uma província ou um distrito).
        -
    *   -   **Vector file**
        -   **Vector file**: um arquivo .shp, .geojson, .gpkg ou .kml na sua pasta do SEPAL. **column** e **value**: filtro opcional.
        -   Com **column** em "All features", todas as feições do arquivo formam a AOI. Escolha uma coluna e depois um valor para manter apenas as feições correspondentes.
    *   -   **Drawn shapes**
        -   Formas desenhadas no mapa com as ferramentas de desenho que aparecem, e um nome opcional em **Select an AOI name**.
        -   Todas as formas desenhadas formam, juntas, a AOI. Sem nome, a AOI é chamada de ``drawn_`` seguido da data e da hora.
    *   -   **Point file**
        -   **Table file**: uma tabela .csv ou .txt. **id**, **latitude** e **longitude**: três colunas diferentes da tabela.
        -   As coordenadas são lidas como graus decimais (WGS84).
    *   -   **GEE Asset name**
        -   **Select an asset**: uma tabela (coleção de feições) ou uma imagem do GEE que você pode ler, escolhida na lista dos seus assets ou informada pelo ID completo.
        -   Para uma tabela, "Column" e "Value" mantêm apenas as feições correspondentes, como em um arquivo vetorial.

.. tip::

    Tudo o que vem depois desta etapa (downloads, harmonização, amostragem, inferência) cresce com a área. Comece com uma província ou um distrito enquanto aprende a usar o aplicativo.

O que acontece quando uma área é selecionada
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Quando uma área é selecionada:

-   A área é desenhada no mapa e o mapa dá zoom nela.
-   Se nenhum projeto estiver aberto, o aplicativo cria um, com o nome da área e a data de hoje (por exemplo, ``Martinique_20261126``). Se já existir um projeto com esse nome, o novo recebe ``_2``, ``_3`` e assim por diante. Consulte `Projeto <risk-project_>`_.
-   A área é salva com o projeto. Uma área desenhada e uma área lida de um arquivo vetorial ou de pontos também são gravadas em ``aoi.geojson`` (em WGS84) na pasta do projeto. Uma área administrativa e um asset do GEE são salvos apenas como referência (o código administrativo ou o ID do asset) e lidos de novo do GEE cada vez que o projeto é aberto.
-   A etapa `Variáveis <risk-variables_>`_ é desbloqueada.

Quando um projeto é aberto de novo, a etapa mostra o método e os campos com que a área foi selecionada, e a área é desenhada no mapa. Uma área que veio de um arquivo vetorial ou de pontos é desenhada a partir da cópia salva no projeto: o arquivo não é lido de novo.

Alterar a AOI
^^^^^^^^^^^^^

Para alterar a AOI, selecione outra área da mesma forma. A nova área substitui imediatamente a AOI do projeto.

.. attention::

    Alterar a AOI não muda mais nada no projeto. As variáveis já adicionadas mantêm a área com que foram adicionadas, e os arquivos já baixados, harmonizados, amostrados ou preditos continuam recortados pela área antiga. Para trabalhar em outra área, crie um novo projeto (consulte `Projeto <risk-project_>`_).

Mensagens comuns
^^^^^^^^^^^^^^^^

"The AOI has been selected"
    A área está selecionada, desenhada no mapa e salva com o projeto.

"Please draw a shape in the map"
    **Drawn shapes** foi escolhido, mas não há nenhuma forma no mapa. Desenhe pelo menos uma forma com as ferramentas de desenho e selecione **Select AOI** de novo.

"No features found where (column) = (value)"
    Nenhuma feição do arquivo vetorial tem esse valor nessa coluna. Escolha outro valor, ou volte **column** para "All features".

"Duplicate column selected — each column must be different"
    Em **Point file**, a mesma coluna foi escolhida duas vezes entre **id**, **latitude** e **longitude**. Escolha três colunas diferentes.

"It seems like you do not have access to the input asset or it does not exist."
    O ID do asset do GEE está errado, ou o asset não está compartilhado com a sua conta do GEE. Verifique o ID e as configurações de compartilhamento do asset no GEE.

.. _risk-variables:

Variáveis
---------

Uma *variável* é uma camada de entrada do modelo de risco: a cobertura florestal de um determinado ano, a elevação, as estradas, as áreas protegidas e assim por diante. A etapa **Variáveis** reúne as *variáveis de origem* do projeto, as camadas tal como vêm da fonte. A etapa `Harmonização <risk-harmonization_>`_ leva depois todas elas para uma única grade.

Abra a etapa **Variáveis** do painel **Fluxo de trabalho**. Até que uma AOI seja selecionada, a etapa fica bloqueada e mostra "Selecione primeiro uma área de interesse".

Uma variável é:

-   **Predefinida**: uma camada pronta, construída no GEE a partir de um conjunto de dados publicado e recortada pela sua AOI (consulte `O catálogo predefinido <risk-variables-catalogue_>`_); ou
-   **Usuário**: os seus próprios dados, como arquivo raster, arquivo vetorial ou asset de imagem do GEE (consulte `Adicionar a sua própria variável <risk-variables-custom_>`_).

Três propriedades de uma variável importam nas etapas seguintes:

-   O *tipo de dado*: raster ou vetor. Uma variável vetorial é rasterizada durante a harmonização.
-   O *tipo de raster*: **Contínuo** para valores medidos (como a elevação) ou **Categórico** para classes e máscaras 0/1. Ele define como a camada é reamostrada, desenhada e usada pelos modelos.
-   O *ano*. Uma variável *estática* não tem ano (elevação, rios). Uma variável *temporal* descreve um ano e é adicionada uma vez para cada ano necessário (a cobertura florestal em 2001, 2010 e 2020 resulta em três variáveis).

Cada variável é armazenada sob uma *chave*: o nome dela, seguido de ``_`` e do ano, quando ela tem um (por exemplo, ``forest_tmf_2010``). A chave também é o nome do arquivo baixado. Duas variáveis não podem ter a mesma chave.

A lista de variáveis
^^^^^^^^^^^^^^^^^^^^

.. shot: variables-list | The Variables step of the demo project before the download: the New variable button, the Source variables (10) table with forest_tmf for 2001, 2010 and 2020, subj, altitude, slope, roads, rivers, towns (2010) and protected_area, all with the status "pending", the subtitle "raster · cloud" and the Download icon, and under the table the Download 10 pending button. Crop to the Workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/variables-list.png
    :alt: A etapa Variáveis com variáveis de origem baixadas e pendentes

De cima para baixo, a etapa contém:

-   uma descrição de uma linha com um botão de informação, que abre **Sobre variáveis e fontes de dados**;
-   o botão **Nova variável**;
-   a tabela **Variáveis de origem**, com o número de variáveis entre parênteses e uma seta para recolhê-la; e
-   o botão de download em lote, exibido apenas enquanto houver variáveis ainda não baixadas (consulte `Baixar as variáveis <risk-variables-download_>`_).

Enquanto não há variáveis, a tabela mostra "Nenhuma variável adicionada ainda."

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Coluna
        -   Descrição
    *   -   **Nome**
        -   O nome da variável. Abaixo dele, uma linha informa o tipo de dado e onde os dados estão agora: "raster · nuvem" para uma camada do GEE ainda não baixada, "raster · local" ou "vector · local" para um arquivo na sua pasta do SEPAL. Um chip **ref** marca a variável a partir da qual o raster de referência do projeto é construído (consulte `Harmonização <risk-harmonization_>`_).
    *   -   **Ano**
        -   O ano de uma variável temporal. Vazio para uma variável estática.
    *   -   **Status**
        -   "pendente": uma camada do GEE aguardando o download; "em execução": o download dela está em andamento; ou "pronto": a variável é um arquivo local.
    *   -   **Ações**
        -   Os botões da linha (veja abaixo). Passe o cursor sobre um botão para ver o nome dele.

As ações da linha, da esquerda para a direita:

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Ação
        -   Descrição
    *   -   **Baixar**
        -   Baixa esta variável do GEE. Exibida apenas nas linhas com status "pendente". Enquanto o download é executado, o botão é uma ampulheta.
    *   -   **Mostrar no mapa** / **Remover do mapa**
        -   Desenha a camada no mapa, ou a retira (consulte `Mostrar uma variável no mapa <risk-variables-map_>`_). Um asset do GEE informado por um ID que não começa nem com ``users/`` nem com ``projects/`` não tem botão de mapa até ser baixado.
    *   -   **Editar**
        -   Abre a caixa de diálogo **Editar variável** (consulte `Editar uma variável <risk-variables-edit_>`_).
    *   -   **Excluir**
        -   Remove a variável do projeto (consulte `Remover uma variável <risk-variables-remove_>`_).

**Editar** e **Excluir** ficam desativados em uma linha enquanto ela está sendo baixada.

Adicionar uma variável predefinida
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: variables-add-predefined | The Add Variable dialog with Source = Predefined, Variable = Forest cover (Hansen GFC), the read-only Variable type (Google Earth Engine asset), Tree cover threshold (%) = 30, Year = 2020 with its hint "Forest cover on 1 January 2020, i.e. the state at the end of 2019.", the read-only Raster type (Categorical), the collapsed Visualization parameters panel and the line "Will be saved as 'forest_gfc_tc30_2020'.". Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/variables-add-predefined.png
    :alt: A caixa de diálogo Adicionar variável preenchida para uma camada predefinida de cobertura florestal

Para adicionar uma variável predefinida:

1.  Selecione **Nova variável**. A caixa de diálogo **Adicionar variável** é aberta.
2.  Deixe **Origem** em **Predefinida**.
3.  Escolha uma camada em **Variável**. A lista é agrupada por tema. Depois que uma camada é escolhida, o ícone de informação no lado direito do campo abre uma descrição da camada: como ela é construída e de onde vêm os dados.
4.  Preencha os campos próprios da camada: os parâmetros dela e o **Ano**, ou o **Ano inicial** e o **Ano final** (consulte `O catálogo predefinido <risk-variables-catalogue_>`_).
5.  Opcional: abra **Parâmetros avançados** ou **Parâmetros de visualização** para alterá-los (veja abaixo).
6.  Selecione **Adicionar** (ou pressione a tecla Enter).

A caixa de diálogo é fechada e a variável entra na lista com o status "pendente". Nada é baixado ainda (consulte `Baixar as variáveis <risk-variables-download_>`_).

Para sair da caixa de diálogo sem adicionar nada, selecione **Cancelar** ou pressione a tecla Esc. Selecionar um ponto fora da caixa de diálogo não a fecha.

Os campos do formulário:

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Campo
        -   O que faz
    *   -   **Origem**
        -   **Predefinida** ou **Usuário**. Padrão: **Predefinida**.
    *   -   **Variável**
        -   A camada do catálogo.
    *   -   **Tipo de variável**
        -   Somente leitura: toda camada predefinida é um **Asset do Google Earth Engine**.
    *   -   Os parâmetros da camada
        -   Campos que dependem da camada, cada um com uma dica abaixo. Eles começam com os valores padrão do catálogo. Uma **Região MapBiomas** é pré-selecionada a partir do país da AOI.
    *   -   **Ano**
        -   Para uma camada temporal: o ano, escolhido entre os anos que a fonte cobre, do mais recente para o mais antigo. O campo começa no ano mais recente. Para as camadas de cobertura florestal, a dica explicita a data, por exemplo "Cobertura florestal em 1º de janeiro de 2020, ou seja, o estado no fim de 2019."
    *   -   **Ano inicial** e **Ano final**
        -   Para uma camada que mapeia uma mudança ao longo de um período, no lugar de **Ano**. Os dois começam vazios e precisam ser escolhidos. O ano final deve ser posterior ao ano inicial. A floresta é considerada em 1º de janeiro do ano inicial, e contam os eventos até 31 de dezembro do ano anterior ao ano final.
    *   -   **Período**
        -   Na maioria das camadas de mudança, acima dos dois anos: **Em um período** (padrão) pede **Ano inicial** e **Ano final**; **Um ano** pede um único **Ano** e mapeia as mudanças desse ano civil. Em várias camadas de clima e de fogo, um campo com o mesmo nome fica abaixo de **Ano** e permite escolher **Ano inteiro** (padrão) ou um mês, de **Janeiro** a **Dezembro**.
    *   -   **Tipo de raster**
        -   Somente leitura: **Contínuo** ou **Categórico**. Em algumas camadas, ele depende de um parâmetro (por exemplo, a **Medida** dos focos de fogo ativo).
    *   -   **Parâmetros avançados**
        -   Um painel recolhido com os parâmetros que a maioria dos usuários não altera, exibido nas camadas que têm algum. O título dele conta os valores que diferem dos padrões, por exemplo "(alterados: 2)". **Restaurar padrões** restaura todos eles.
    *   -   **Parâmetros de visualização**
        -   Um painel recolhido com as cores da camada no mapa (consulte `Parâmetros de visualização <risk-variables-vis_>`_).

Abaixo dos campos, uma linha mostra a chave que a variável vai receber, por exemplo "Será salvo como 'forest_gfc_tc30_2020'.". Os parâmetros fazem parte do nome: um valor diferente do padrão acrescenta a ele um código curto (``roads_grip``, ``slope_pct``, ``precipitation_sep``), e alguns parâmetros são sempre escritos (``forest_gfc_tc30``, ``temperature_2m_median``). Assim, a mesma camada pode ser adicionada várias vezes com configurações diferentes, cada uma como uma variável própria.

Se a chave já estiver em uso no projeto, a linha mostra "'forest_gfc_tc30_2020' já existe — criar vai substituí-lo." e **Adicionar** pede confirmação na caixa de diálogo **Substituir variável?**. Substituir uma variável que já foi baixada a coloca de volta em "pendente": ela precisa ser baixada de novo.

Um ano, um mês ou uma fonte para os quais o conjunto de dados não tem dados é recusado em vermelho dentro da caixa de diálogo, antes que qualquer coisa seja enviada ao GEE.

.. _risk-variables-catalogue:

O catálogo predefinido
^^^^^^^^^^^^^^^^^^^^^^

O catálogo contém 26 camadas em oito grupos. Nas tabelas abaixo, *avançado* indica um parâmetro que fica no painel **Parâmetros avançados**, e o primeiro valor listado para um parâmetro é o padrão, salvo indicação em contrário. Todas as camadas são rasters recortados pela AOI. As camadas binárias contêm 1 onde o elemento está presente e 0 nos demais locais.

Terreno
"""""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variável
        -   Dados
        -   O que fornece
        -   Parâmetros
    *   -   **Altitude (MDE)**
        -   Um modelo digital de elevação (MDE): NASA SRTM de 30 m por padrão.
        -   Elevação em metros. Contínua, estática.
        -   **Fonte de elevação** (avançado): **SRTM (NASA)**, **Copernicus GLO-30** ou **NASADEM**.
    *   -   **Declividade (MDE)**
        -   Os mesmos modelos de elevação.
        -   Declividade do terreno. Contínua, estática.
        -   **Fonte de elevação** (avançado), como na altitude. **Unidade de declividade** (avançado): **Graus** ou **Porcentagem** (45° = 100 %).

Infraestrutura
""""""""""""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variável
        -   Dados
        -   O que fornece
        -   Parâmetros
    *   -   **Áreas protegidas (WDPA)**
        -   A World Database on Protected Areas (WDPA) e, opcionalmente, a base de dados de outras medidas efetivas de conservação baseadas em área (OECMs).
        -   Máscara binária, 1 = dentro de uma área protegida. Estática com **Atual**, uma variável por ano com **Por ano**.
        -   **Período**: **Atual** (todos os sítios que constam hoje na base de dados) ou **Por ano** (os sítios designados até 31 de dezembro do **Ano** escolhido, a partir de 2000; os limites são os de hoje). Avançado: **Status** (padrão: **Designado**, **Inscrito**, **Estabelecido** e **Proposto**; **Adotado** pode ser acrescentado), **Tipos de sítio** (**Áreas protegidas**, padrão, e **OECMs**), **Categorias da IUCN** (quatro grupos de categorias da União Internacional para a Conservação da Natureza, todos selecionados), **Tipo de designação** (**Nacional**, **Internacional**, **Regional**, todos selecionados) e **Áreas marinhas** (**Incluir áreas marinhas** ou **Excluir áreas marinhas**).
    *   -   **Estradas (OSM / GRIP4)**
        -   OpenStreetMap (OSM) por padrão, ou o Global Roads Inventory Project (GRIP4), um retrato de cerca de 2018.
        -   Máscara binária, 1 = estrada. Estática.
        -   **Fonte das estradas** (avançado): **OpenStreetMap** ou **GRIP4 (~2018)**. Com o GRIP4, **Tipos de via** (avançado): **Rodovias expressas**, **Vias principais**, **Vias secundárias**, **Vias terciárias** e **Vias locais**, todos selecionados por padrão. Um tipo de via ausente da AOI resulta em uma camada só com zeros.
    *   -   **Cidades / áreas urbanas (JRC GHSL)**
        -   A Global Human Settlement Layer (GHSL) do Joint Research Centre (JRC).
        -   Máscara binária, 1 = urbano, para a época quinquenal mais próxima do ano escolhido. Temporal.
        -   **Ano**: a partir de 1975. **Definição de urbano** (avançado): **Limiares de população + construído** (padrão), com **Limiar de população** (1 a 999, padrão 15 pessoas por célula de 100 m) e **Limiar de construído (m²)** (1 a 999, padrão 90); ou **Classes do modelo de assentamentos (SMOD)**, com **Classes de assentamento** (sete classes a 1 km; as quatro urbanas são selecionadas por padrão).

Água
""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variável
        -   Dados
        -   O que fornece
        -   Parâmetros
    *   -   **Rios (OSM)**
        -   A OSM Water Layer.
        -   Máscara binária, 1 = água. Estática.
        -   **Classes de água** (avançado): **Lago ou rio grande**, **Rio principal**, **Canal** e **Córrego** estão selecionados; **Oceano** pode ser acrescentado.
    *   -   **Água superficial (JRC GSW)**
        -   JRC Global Surface Water, versão 1.4 (1984 a 2021, 30 m).
        -   Máscara binária, 1 = água. Estática. As mudanças posteriores a 2021 não estão incluídas.
        -   **Ocorrência mínima de água (%)** (avançado): 1 a 100, padrão 1. **Tipos de água** (avançado): **Permanente** e **Sazonal** estão selecionados; **Efêmera** pode ser acrescentado.
    *   -   **Água superficial (MapBiomas)**
        -   MapBiomas Água para o Brasil, a Bolívia e o Peru.
        -   Máscara binária, 1 = água no ano ou no mês escolhido. Temporal.
        -   **Região MapBiomas**: **Brasil**, **Bolívia** ou **Peru**. **Ano**: a partir de 1985. **Período**: **Ano inteiro** ou um mês (o Peru tem apenas mapas anuais).

Floresta
""""""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variável
        -   Dados
        -   O que fornece
        -   Parâmetros
    *   -   **Cobertura florestal (Hansen GFC)**
        -   Hansen Global Forest Change (GFC).
        -   Máscara binária, 1 = floresta em 1º de janeiro do ano escolhido: os pixels acima do limiar de cobertura arbórea em 2000, menos a perda de todos os anos anteriores. Temporal.
        -   **Limiar de cobertura arbórea (%)**: 1 a 100, padrão 30. **Ano**: a partir de 2001.
    *   -   **Cobertura florestal (JRC TMF)**
        -   JRC Tropical Moist Forest (TMF), mudanças anuais.
        -   Máscara binária, 1 = floresta em 1º de janeiro do ano escolhido. Temporal.
        -   **Ano**: a partir de 2001. **Definição de floresta** (avançado): **Somente floresta não perturbada**, **Floresta não perturbada + degradada** ou **Não perturbada + degradada + regeneração**.
    *   -   **Cobertura do solo (MapBiomas)**
        -   A cobertura do solo anual do MapBiomas para a região escolhida.
        -   Uma máscara 0/1 dos grupos de cobertura do solo selecionados, uma máscara 0/1 de uma classe, ou um mapa com uma classe por grupo. Temporal.
        -   **Região MapBiomas**: **Brasil**, **Pan-Amazônia**, **Bolívia**, **Colômbia**, **Equador**, **Paraguai**, **Peru** ou **Venezuela**. **Saída**: **Máscara dos grupos escolhidos**, **Máscara de uma classe** ou **Uma classe por grupo**. Com a máscara, **Grupos com valor 1**: **Floresta** (padrão), **Outra vegetação natural**, **Agropecuária**, **Não vegetado**, **Água**. Com uma classe, **Classe com valor 1**: uma classe da legenda MapBiomas da região, por exemplo **Cultura de palma (dendê)**, **Mineração** ou **Área urbanizada**; uma classe que tem subclasses as inclui. **Ano**: a partir de 1985; o último ano depende da região.

Mudança florestal
"""""""""""""""""

Estas camadas são *alvos* prontos: o evento que o modelo aprende a predizer. Elas contêm 1 onde a floresta presente no início mudou durante o período, 0 onde ela permaneceu e sem dados onde não havia floresta no início. Todas recebem um **Ano inicial** e um **Ano final**.

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variável
        -   Dados
        -   O que fornece
        -   Parâmetros
    *   -   **Desmatamento (Hansen GFC)**
        -   Hansen GFC.
        -   1 = floresta em 1º de janeiro do ano inicial que é perdida antes de 1º de janeiro do ano final.
        -   **Limiar de cobertura arbórea (%)**: 1 a 100, padrão 30. **Período** e depois os anos, a partir de 2001.
    *   -   **Desmatamento (JRC TMF)**
        -   JRC TMF, mudanças anuais.
        -   1 = floresta no início que, no fim, é área desmatada, regeneração ou água nova. A degradação sozinha não conta.
        -   **Período** e depois os anos, a partir de 2001. **Definição de floresta** (avançado), como na cobertura florestal TMF.
    *   -   **Desmatamento (MapBiomas)**
        -   O produto de desmatamento e vegetação secundária do MapBiomas.
        -   1 = vegetação no início que é suprimida antes do ano final.
        -   **Região MapBiomas**: **Brasil**, **Bolívia**, **Paraguai** ou **Peru**. **Período** e depois os anos; o primeiro ano depende da região. **Vegetação considerada** (avançado): **Vegetação primária** ou **Vegetação primária e secundária**.
    *   -   **Degradação florestal (JRC TMF)**
        -   JRC TMF, mudanças anuais.
        -   1 = floresta não perturbada no início que é registrada como degradada em algum ano do período; 0 = floresta ainda não perturbada no fim.
        -   **Período** e depois os anos, a partir de 2001.
    *   -   **Exploração seletiva de madeira (MapBiomas Brasil)**
        -   A coleção de degradação do MapBiomas Brasil (1988 a 2024). A AOI precisa estar dentro do Brasil.
        -   **Por ano**: 1 = explorado no ano. **Em um período**: 1 = explorado pelo menos uma vez no período; os pixels que não eram floresta nativa no início ficam de fora.
        -   **Período**: **Por ano** (padrão, com um **Ano**) ou **Em um período** (com um **Ano inicial** e um **Ano final**).

Fogo
""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variável
        -   Dados
        -   O que fornece
        -   Parâmetros
    *   -   **Área queimada (MODIS / VIIRS)**
        -   Os produtos mensais de área queimada MODIS MCD64A1 (a partir de novembro de 2000) ou VIIRS VNP64A1 (a partir de março de 2012), com cerca de 463 m.
        -   Máscara binária, 1 = queimado durante o ano ou o mês escolhido. Temporal.
        -   **Ano**: a partir de 2001. **Período**: **Ano inteiro** ou um mês. **Sensor** (avançado): **MODIS (MCD64A1)** ou **VIIRS (VNP64A1)**.
    *   -   **Área queimada (MapBiomas)**
        -   MapBiomas Fogo para o Brasil, a Colômbia, o Paraguai e o Peru, 30 m.
        -   Máscara binária, 1 = queimado durante o ano ou o mês escolhido. Temporal.
        -   **Região MapBiomas**. **Ano**; o primeiro ano depende da região. **Período**: **Ano inteiro** ou um mês. **Fonte da área queimada** (avançado): **Coleção MapBiomas Fogo** ou **Monitor do Fogo (Brasil, mensal)**, para os meses recentes a partir de janeiro de 2019.
    *   -   **Focos de fogo ativo (MODIS / VIIRS / FIRMS)**
        -   Detecções de fogo ativo, com cerca de 1 km.
        -   Para o ano ou o mês escolhido: uma máscara 0/1 de qualquer detecção, o número de dias com fogo ou a potência radiativa máxima do fogo em megawatts (MW). Temporal. Categórica para a máscara, contínua para as outras duas medidas.
        -   **Medida**: **Qualquer detecção (0/1)**, **Dias com fogo** ou **Potência radiativa máxima (MW)**. **Ano**: a partir de 2001. **Período**. Avançado: **Confiança da detecção** (**Baixa ou maior**, **Nominal ou maior** por padrão, **Somente alta**) e **Fonte** (**MODIS (MOD14A1 + MYD14A1)**, **VIIRS (VNP14A1)** ou **NASA FIRMS**, que não tem potência radiativa).
    *   -   **Histórico de fogo (MODIS)**
        -   Área queimada MODIS por padrão, ou focos de fogo ativo MODIS.
        -   No início do ano ou do mês escolhido, olhando alguns anos para trás: quantos desses intervalos de 12 meses tiveram fogo, ou os anos inteiros desde o último fogo. O próprio período nunca é incluído. Contínua, temporal.
        -   **Medida**: **Anos com fogo** ou **Anos desde o último fogo**. **Janela (anos)**: 1 a 20, padrão 10. **Ano**. **Período**. **Dados de fogo** (avançado): **Área queimada** ou **Focos ativos**.
    *   -   **Histórico de fogo (MapBiomas)**
        -   A área queimada anual do MapBiomas Fogo, 30 m.
        -   Em 1º de janeiro do ano escolhido, olhando alguns anos para trás: quantos desses anos tiveram queimada, ou os anos inteiros desde o último fogo. Contínua, temporal.
        -   **Região MapBiomas**: **Brasil**, **Colômbia**, **Paraguai** ou **Peru**. **Medida** e **Janela (anos)**, como acima. **Ano**.

Clima
"""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variável
        -   Dados
        -   O que fornece
        -   Parâmetros
    *   -   **Precipitação (ERA5-Land / CHIRPS)**
        -   Totais mensais do ERA5-Land (cerca de 11 km) ou chuva diária do CHIRPS (cerca de 5,5 km, apenas entre 50°S e 50°N).
        -   Precipitação total em mm para o ano ou o mês escolhido. Contínua, temporal.
        -   **Ano**: a partir de 2001. **Período**: **Ano inteiro** ou um mês. **Dados de chuva** (avançado): **ERA5-Land** ou **CHIRPS**.
    *   -   **Temperatura 2 m (ERA5-Land)**
        -   ERA5-Land, cerca de 11 km.
        -   Temperatura do ar a 2 m em °C para o ano ou o mês escolhido. Contínua, temporal.
        -   **Métrica de agregação**: **Média**, **Máximo**, **Mínimo** ou **Mediana** (padrão). Ela combina as 12 médias mensais no caso de um ano inteiro, ou as médias diárias no caso de um único mês. **Ano**: a partir de 2001. **Período**.
    *   -   **Período seco (CHIRPS / ERA5-Land)**
        -   Chuva diária do CHIRPS (padrão) ou do ERA5-Land.
        -   Secura no início do ano ou do mês escolhido, medida em uma janela retrospectiva. Contínua, temporal. Os resultados dependem fortemente da fonte e do limiar.
        -   **Medida**: **Dias sem chuva**, **Dias secos** ou **Chuva total (mm)**. **Limiar de chuva (mm/dia)**: 1 a 50, padrão 1 (não é pedido para a chuva total). **Janela (dias)**: 7 a 999, padrão 365. **Ano**: a partir de 2001. **Período**. **Dados de chuva** (avançado): **CHIRPS** (padrão) ou **ERA5-Land**.

Unidades administrativas
""""""""""""""""""""""""

.. list-table::
    :header-rows: 1
    :widths: 20 20 30 30

    *   -   Variável
        -   Dados
        -   O que fornece
        -   Parâmetros
    *   -   **Subjurisdição (FAO GAUL)**
        -   FAO GAUL, edição de 2024.
        -   Um raster categórico em que cada unidade administrativa da AOI tem um valor próprio. Estática. É usada para estratificar os modelos REDD+ Jurisdicional e Aninhado (JNR) (consulte `Os modelos <risk-models_>`_).
        -   **Nível administrativo** (avançado): **Distrito (nível 2)** (padrão) ou **Província (nível 1)**.

.. note::

    Uma camada do MapBiomas precisa de uma AOI que esteja dentro da região escolhida. A verificação é feita quando a camada é baixada, e o download dessa camada é interrompido se menos de 95 % da AOI estiver dentro da região.

.. _risk-variables-custom:

Adicionar a sua própria variável
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: variables-add-custom | The Add Variable dialog with Source = User, Name = "concessions", Variable type = Local raster file, a GeoTIFF picked in Select file, Year (optional) empty, Raster type = Categorical, the Visualization parameters panel open with the two classes 0 Absent and 1 Present, the Palette button and the legend preview, and the line "Will be saved as 'concessions'.". Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/variables-add-custom.png
    :alt: A caixa de diálogo Adicionar variável preenchida para um arquivo raster local

Para adicionar a sua própria camada:

1.  Selecione **Nova variável**.
2.  Defina **Origem** como **Usuário**.
3.  Digite um **Nome**.
4.  Escolha o **Tipo de variável**: **Arquivo raster local**, **Asset do Google Earth Engine** ou **Arquivo vetorial local**.
5.  Preencha os campos desse tipo (veja a tabela abaixo).
6.  Selecione **Adicionar** (ou pressione a tecla Enter).

.. list-table::
    :header-rows: 1
    :widths: 25 20 55

    *   -   Campo
        -   Exibido para
        -   O que faz
    *   -   **Nome**
        -   Todos os tipos
        -   O nome da variável nas listas, nas legendas e nos nomes de arquivo. Obrigatório. A linha abaixo do campo mostra a chave que a variável recebe ("Será salvo como '…'.") ou avisa que a chave já existe.
    *   -   **Tipo de variável**
        -   Todos os tipos
        -   De onde vem a camada. Padrão: **Arquivo raster local**.
    *   -   **Selecionar arquivo**
        -   Arquivos raster e vetoriais
        -   Um arquivo na sua pasta do SEPAL. Um arquivo raster é um arquivo .tif, .tiff, .vrt ou .nc. Um arquivo vetorial é um arquivo .geojson, .json, .gpkg ou .shp.
    *   -   **Select an asset**
        -   Asset do GEE
        -   Uma imagem do GEE, escolhida na lista dos seus assets de imagem ou informada pelo ID completo. As tabelas não são listadas: uma variável vinda de um asset do GEE é um raster.
    *   -   **Banda**
        -   Arquivo raster e asset do GEE
        -   Exibido apenas quando o raster tem duas bandas ou mais: uma variável usa uma única banda. O campo começa na primeira banda. Um raster com uma só banda é usado como está.
    *   -   **Escala (m, opcional)**
        -   Asset do GEE
        -   O tamanho do pixel, em metros, usado quando o asset é baixado. Se ficar vazio, o asset é baixado a 30 m.
    *   -   **Ano (opcional)**
        -   Todos os tipos
        -   O ano de uma camada temporal, para que o mesmo nome possa ser adicionado uma vez por ano. Deixe vazio para uma camada estática.
    *   -   **Tipo de raster**
        -   Arquivo raster e asset do GEE
        -   **Contínuo** para valores medidos ou **Categórico** para classes e máscaras 0/1. Padrão: **Categórico**.
    *   -   **Método de rasterização**
        -   Arquivo vetorial
        -   Como as feições viram pixels durante a harmonização: ``binary`` resulta em 1 onde há uma feição e 0 nos demais locais; ``unique`` resulta em um valor por feição. Padrão: ``binary``.
    *   -   **Parâmetros de visualização**
        -   Todos os tipos
        -   Um painel recolhido com as cores da camada no mapa (consulte `Parâmetros de visualização <risk-variables-vis_>`_).

Assim que um raster é escolhido, o aplicativo lê as bandas dele ("Lendo as bandas…"). **Adicionar** fica desativado enquanto elas são lidas, e também se elas não puderem ser lidas ("Não foi possível ler as bandas: …").

Um arquivo local é usado onde está: o aplicativo não o copia para o projeto. Um asset do GEE é adicionado com o status "pendente" e é baixado como uma camada predefinida, recortado pela AOI.

.. tip::

    Uma variável não precisa estar na grade, na extensão ou no sistema de referência de coordenadas do projeto. A etapa `Harmonização <risk-harmonization_>`_ alinha todas as camadas.

.. _risk-variables-vis:

Parâmetros de visualização
^^^^^^^^^^^^^^^^^^^^^^^^^^

O painel **Parâmetros de visualização** define como uma camada é desenhada no mapa e na legenda. Ele nunca altera os dados. Os campos dependem do tipo de raster, e uma prévia da legenda fecha o painel.

.. shot: variables-vis-continuous | The Add Variable dialog for a User variable of type Local raster file with Raster type = Continuous and the Visualization parameters panel open: Colour ramp (low to high) = Viridis with its colour bar, the Invert ramp switch, Min and Max filled in after Stretch to the layer's values (2–98 %), the hint under that button, and the gradient legend preview with its three ticks. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/variables-vis-continuous.png
    :alt: Os campos de visualização de uma camada contínua

Para uma camada contínua:

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Opção
        -   O que faz
    *   -   **Rampa de cores (do baixo ao alto)**
        -   As cores do valor mais baixo ao mais alto: **Escala de cinza** (padrão para as suas próprias camadas), **Azuis**, **Verdes**, **Laranjas**, **Frio a quente**, **Viridis**, **Terreno**, **Calor** ou **Magma**. Uma camada predefinida cuja rampa própria não é nenhuma dessas também a oferece, em primeiro lugar na lista, como **Padrão**.
    *   -   **Inverter rampa**
        -   Inverte a rampa.
    *   -   **Mín.** e **Máx.**
        -   Os valores nas duas extremidades da rampa. Deixe os dois vazios para que o aplicativo ajuste a rampa aos valores da própria camada. Preencha os dois ou nenhum, com **Mín.** menor que **Máx.**
    *   -   **Ajustar aos valores da camada (2–98 %)**
        -   Somente para as suas próprias camadas. Lê os percentis 2 e 98 da camada (no caso de um asset do GEE, sobre a AOI) e os escreve em **Mín.** e **Máx.**

Para uma camada categórica, o painel lista as classes, uma linha por valor:

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Opção
        -   O que faz
    *   -   **Encontrar as classes na camada**
        -   Somente para as suas próprias camadas. Lista os valores encontrados em uma amostra da camada (no caso de um asset do GEE, sobre a AOI). As classes já listadas mantêm a cor, o rótulo e a visibilidade. Um valor raro pode passar despercebido: adicione-o manualmente. Para um arquivo vetorial com o método ``unique``, o botão lista uma classe por feição, na ordem do arquivo, nomeada a partir da primeira coluna de texto do arquivo.
    *   -   Quadrado de cor
        -   Abre um seletor de cores para a classe.
    *   -   **Rótulo**
        -   O nome da classe na legenda.
    *   -   Ícone de olho
        -   Oculta ou mostra a classe. Uma classe oculta é desenhada transparente, assim como todo valor que não está na lista. Pelo menos uma classe precisa continuar visível.
    *   -   Ícone de X
        -   Remove a classe da lista.
    *   -   **Adicionar um valor**
        -   Adiciona uma classe para o número inteiro digitado (selecione o ícone de mais ou pressione a tecla Enter).
    *   -   **Paleta**
        -   Recolore todas as classes a partir de uma paleta: **Set1**, **Set2**, **Tab10** ou **Paired**.

Uma camada categórica comporta no máximo 50 classes. Uma nova camada própria começa com duas classes, 0 (**Ausente**) e 1 (**Presente**). Para um arquivo vetorial com o método ``binary``, a classe 0 começa oculta, de modo que apenas as feições são desenhadas sobre o mapa base. Um arquivo vetorial com o método ``unique`` começa sem nenhuma classe e pode ser adicionado assim: nesse caso, ele é desenhado com cores automáticas.

Para uma camada predefinida, o painel começa com as cores do próprio catálogo. Quando um campo difere delas, o título do painel passa a ser "Parâmetros de visualização (alterados)", e **Restaurar padrão** restaura o estilo do catálogo. A camada **Subjurisdição (FAO GAUL)** não tem campos: "As cores são atribuídas aleatoriamente, uma por valor."

.. _risk-variables-download:

Baixar as variáveis
^^^^^^^^^^^^^^^^^^^

Uma camada do GEE, seja predefinida ou um asset seu, precisa ser baixada antes de poder ser harmonizada. Para baixar:

-   uma variável, selecione **Baixar** na linha dela; ou
-   todas as variáveis ainda não baixadas, selecione o botão abaixo da tabela, por exemplo **Baixar 2 pendentes**.

O número no botão conta as variáveis com status "pendente" cujo download ainda não começou. Enquanto há downloads em execução, o botão fica apenas com contorno e mostra uma ampulheta. Ele ainda inicia as variáveis que não estão sendo baixadas. Quando todas as variáveis pendentes já estão sendo baixadas, ele mostra **Baixar** e não faz nada. O botão desaparece quando todas as variáveis são locais.

.. shot: variables-download | The Variables step of the demo project while the bulk download of its ten variables runs: the rows being downloaded with the status "running" and an hourglass in place of their Download button, their Edit and Delete icons greyed, the outlined bulk button with its hourglass, and the task notification "Downloading layer …/10: '…'" with its tile count "'…' — tile …/…". Crop to the Workflow panel plus the notification.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/variables-download.png
    :alt: Duas variáveis sendo baixadas, com a notificação de progresso

O que um download faz:

-   O GEE constrói a camada e a recorta pela AOI. O aplicativo a obtém bloco por bloco e grava um GeoTIFF por variável na pasta ``data_raw`` do projeto, com o nome da chave da variável (por exemplo, ``forest_tmf_2010.tif``).
-   O arquivo está em coordenadas geográficas (EPSG:4326). O tamanho do pixel é de 30 m, exceto nas camadas cuja fonte é mais grosseira (por exemplo, cerca de 463 m na área queimada MODIS e cerca de 11 km no ERA5-Land) e no seu próprio asset com uma **Escala (m, opcional)**.
-   Os rasters são exportados um de cada vez. Um download iniciado enquanto outro está em execução aguarda a vez.
-   Depois que o arquivo é gravado, a variável passa a ser um raster local: a linha dela mostra "raster · local" e "pronto". O projeto é salvo.

Uma notificação acompanha o trabalho: "Baixando camadas do GEE" em um download em lote ou "Baixando a camada '(nome)'" em uma única linha e depois, para cada camada, "Baixando a camada 1/3: '(nome)'", os blocos dela ("'(nome)' — bloco 3/12") e, quando ela aguarda atrás de outro download, "'(nome)' — na fila, aguardando o término de outro download".

Em um download em lote, uma camada que falha não interrompe as demais: as camadas baixadas antes e depois dela são mantidas, e a notificação termina com "Falha no download: …" e o motivo.

Se já houver no projeto um arquivo com o nome da variável (por exemplo, depois que a variável foi removida sem excluir o arquivo), o aplicativo pergunta antes, na caixa de diálogo **Esta camada já foi baixada** ou **Algumas camadas já foram baixadas**. A caixa de diálogo lista cada arquivo com o tamanho e a data:

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Botão
        -   O que faz
    *   -   **Baixar novamente**
        -   Baixa de novo e substitui os arquivos.
    *   -   **Manter existentes**
        -   Usa os arquivos como estão e baixa apenas as outras camadas.
    *   -   **Cancelar**
        -   Não inicia nada.

.. _risk-variables-subj:

O aviso de subjurisdição
""""""""""""""""""""""""

A camada **Subjurisdição (FAO GAUL)** atribui um número a cada unidade administrativa, começando em 1. Quando ela é baixada, o aplicativo conta as unidades da AOI:

-   Até 254 unidades, a camada é salva como raster de 8 bits e nada é exibido.
-   A partir de 255 unidades, a camada é salva como raster de 16 bits para que cada unidade mantenha seu próprio valor, e um aviso informa isso: "(nome): (n) unidades administrativas, salvo como raster de 16 bits para que cada unidade mantenha seu próprio valor."
-   Acima de 999 unidades, o aviso acrescenta que a estratificação JNR distingue no máximo 999 unidades: "use o nível de província ou uma AOI menor para modelos JNR." Para segui-lo, adicione a camada de novo com **Nível administrativo** definido como **Província (nível 1)**, ou trabalhe em uma AOI menor.

.. _risk-variables-map:

Mostrar uma variável no mapa
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Selecione **Mostrar no mapa** em uma linha para desenhar a variável. O botão mostra uma ampulheta enquanto a camada carrega e depois se transforma em **Remover do mapa**. Várias variáveis podem estar no mapa ao mesmo tempo.

-   Uma camada do GEE com status "pendente" é desenhada pelo GEE, antes de qualquer download. É a maneira mais rápida de conferir uma camada e os parâmetros dela.
-   Um raster local é desenhado a partir do arquivo.
-   Um arquivo vetorial local é desenhado como contornos, nas cores das classes dele.

Uma variável raster acrescenta a legenda dela ao mapa: um quadrado de cor por classe em uma camada categórica, ou uma barra de cores com o valor mais baixo e o mais alto em uma camada contínua, com a unidade quando o catálogo a conhece (por exemplo, metros para a altitude). Uma camada desenhada com cores aleatórias, como as subjurisdições, é marcada com "Categórico — cores atribuídas aleatoriamente". Uma variável vetorial não tem legenda.

As cores são as dos `Parâmetros de visualização <risk-variables-vis_>`_ da variável. Uma camada própria que não tem nenhum é desenhada em preto e branco (categórica) ou em tons de cinza ajustados aos valores dela (contínua).

Abrir outro projeto limpa o mapa.

.. _risk-variables-edit:

Editar uma variável
^^^^^^^^^^^^^^^^^^^

Selecione **Editar** em uma linha para abrir a caixa de diálogo **Editar variável**. Ela é a caixa de diálogo **Adicionar variável**, preenchida com as configurações da variável, e o botão dela mostra **Salvar**. Uma camada predefinida já baixada é aberta no formulário do catálogo, com os parâmetros dela.

O que **Salvar** faz depende do que mudou:

.. list-table::
    :header-rows: 1
    :widths: 35 65

    *   -   Alteração
        -   Efeito
    *   -   Nada
        -   A caixa de diálogo é fechada. A variável não é alterada.
    *   -   Apenas os **Parâmetros de visualização**
        -   As novas cores são salvas. Os arquivos e a cópia harmonizada são mantidos, e uma camada que está no mapa é redesenhada.
    *   -   Qualquer outra coisa (a camada, um parâmetro, o ano, o nome, o arquivo, o asset, a banda, a escala, o tipo de raster ou o método de rasterização)
        -   A variável é construída de novo. Uma camada do GEE volta a "pendente" e precisa ser baixada de novo. A cópia harmonizada dela é descartada, portanto a variável precisa ser harmonizada de novo. A camada dela é retirada do mapa.

.. attention::

    Se a variável editada for a origem do raster de referência, o raster de referência é redefinido e o aplicativo avisa: "O raster de referência foi redefinido porque a sua camada de origem '(nome)' mudou — defina-o novamente na etapa Harmonização."

Os detalhes de uma variável (os parâmetros, se ela usa as cores do catálogo, a grade e o caminho do arquivo) são mostrados pelo botão **Detalhes** da etapa `Harmonização <risk-harmonization_>`_, e não nesta etapa.

.. _risk-variables-remove:

Remover uma variável
^^^^^^^^^^^^^^^^^^^^

.. shot: variables-remove | The "Remove variable?" dialog for the downloaded altitude variable: the message "Remove 'altitude' from this project? This cannot be undone.", the unticked checkbox "Also delete the file from disk (… MB)", the file path data_raw/altitude.tif under it, and the Cancel and Remove buttons. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/variables-remove.png
    :alt: A caixa de diálogo Remover variável com a caixa de seleção para excluir o arquivo

Para remover uma variável:

1.  Selecione **Excluir** na linha dela. A caixa de diálogo **Remover variável?** é aberta.
2.  Opcional: marque "Excluir também o arquivo do disco (tamanho)" para excluir também o arquivo da variável. A caixa de diálogo lista os arquivos afetados.
3.  Selecione **Remover**.

A variável sai da lista e do mapa, e o projeto é salvo imediatamente. Esta ação não pode ser desfeita.

A caixa de seleção nunca vem marcada, e só é oferecida quando marcá-la excluiria alguma coisa:

-   Para uma camada baixada, ela exclui o GeoTIFF da pasta ``data_raw`` do projeto e os arquivos que o acompanham. O aplicativo confirma: "1 arquivo(s) excluído(s) do disco (…)." Sem a marcação, o arquivo permanece, e o aplicativo o encontra de novo se a mesma variável for adicionada e baixada mais tarde.
-   Um arquivo fora da pasta do projeto, como um arquivo raster ou vetorial seu, nunca é excluído. A caixa de diálogo avisa: "O arquivo está fora da pasta deste projeto (…) e será mantido: apenas arquivos criados pelo aplicativo são excluídos."
-   Um arquivo que outra variável do projeto também usa é mantido: "O arquivo também é usado por '(nome)' e será mantido."
-   Uma camada com status "pendente" não tem arquivo, portanto a caixa de diálogo não mostra a caixa de seleção.

Se a variável for a origem do raster de referência, a caixa de diálogo acrescenta "Ela é a origem do raster de referência, portanto o raster de referência também será limpo.", e depois da remoção o raster de referência precisa ser definido de novo na etapa `Harmonização <risk-harmonization_>`_.

Mensagens comuns
^^^^^^^^^^^^^^^^

"Selecione uma variável na lista."
    **Adicionar** foi selecionado com **Origem** em **Predefinida** e nenhuma camada escolhida. Escolha uma camada em **Variável**.

"O ano é obrigatório para esta variável."
    A camada é temporal. Escolha um **Ano**.

"(campo): escolha um ano da lista."
    Um **Ano inicial**, um **Ano final** ou o **Ano** está vazio, ou não é oferecido com as configurações atuais. Escolha-o de novo na lista.

"O ano final deve ser posterior ao ano inicial."
    Escolha um **Ano final** posterior ao **Ano inicial**.

"(campo) deve ser um número inteiro entre (mín.) e (máx.)."
    Um parâmetro numérico está vazio, não é um número inteiro ou está fora do intervalo. Digite um valor dentro do intervalo indicado.

"Selecione pelo menos uma opção para (campo)."
    Um parâmetro com várias opções não tem nenhuma selecionada. Selecione pelo menos uma.

"Sem dados para (ano): esta camada precisa de dados de (início) a (fim) e a fonte escolhida cobre de (primeiro) a (último). Escolha outro ano, período ou fonte."
    O conjunto de dados não cobre o período pedido. Escolha outro **Ano**, outro **Período** ou outra fonte em **Parâmetros avançados**.

"O NASA FIRMS não tem potência radiativa do fogo. Escolha MODIS ou VIIRS como fonte, ou outra medida."
    Para os focos de fogo ativo, altere a **Fonte** em **Parâmetros avançados**, ou a **Medida**.

"O MapBiomas (região) tem esta camada de (primeiro) a (último)."
    O ano está fora da coleção dessa região. Escolha um ano dentro do intervalo, ou outra **Região MapBiomas**.

"Apenas (n)% da AOI está dentro do MapBiomas (região) (é preciso pelo menos 95%). Escolha a região do MapBiomas que contém a AOI."
    Exibida quando uma camada do MapBiomas é baixada. Edite a variável e escolha a região que contém a AOI. Se nenhuma região a contiver, a camada não pode ser usada para esta AOI.

"O nome da variável é obrigatório."
    Digite um **Nome** para a sua própria variável.

"Não foi possível ler as bandas: (erro)"
    O arquivo raster ou o asset do GEE não pôde ser aberto. Verifique se o arquivo é um raster válido, ou se o asset existe e está compartilhado com a sua conta do GEE, e escolha-o de novo.

"Mín. e Máx. devem ser números, com Mín. menor que Máx., ou ambos vazios."
    Em **Parâmetros de visualização**, preencha **Mín.** e **Máx.**, ou limpe os dois.

"Encontre as classes ou adicione um valor."
    Uma camada categórica não tem nenhuma classe listada. Selecione **Encontrar as classes na camada**, ou digite um valor em **Adicionar um valor**.

"Mostre pelo menos uma classe."
    Todas as classes estão ocultas. Selecione o ícone de olho de pelo menos uma classe.

"Digite um número inteiro que ainda não esteja na lista."
    O valor digitado em **Adicionar um valor** não é um número inteiro, ou já está na lista.

"Esta camada tem valores não inteiros: mude seu tipo de raster para contínuo."
    **Encontrar as classes na camada** encontrou valores decimais. Defina **Tipo de raster** como **Contínuo**.

"Mais de 50 valores: esta camada parece contínua."
    **Encontrar as classes na camada** encontrou mais valores do que uma camada categórica pode listar. Defina **Tipo de raster** como **Contínuo**, ou liste manualmente os valores a desenhar.

"Mais de 50 feições: a camada é desenhada com cores automáticas."
    Um arquivo vetorial com o método ``unique`` tem mais feições do que a lista de classes comporta. A variável ainda pode ser adicionada.

"Só 0 e 1 foram encontrados: 0 começa oculto (transparente). Clique no olho dele para desenhá-lo."
    Não é um erro. Selecione o ícone de olho da classe 0 para desenhá-la também.

"'(chave)' já existe — criar vai substituí-lo."
    Já há no projeto uma variável com o mesmo nome e o mesmo ano. Altere o nome, o ano ou um parâmetro para manter as duas, ou confirme a substituição.

"Falha no download: (erro)"
    O download de uma camada foi interrompido. O motivo vem depois da mensagem. As camadas baixadas antes da falha são mantidas. Corrija a causa quando a mensagem indicar uma (por exemplo, uma região do MapBiomas) e selecione **Baixar** de novo.

"O raster de referência foi redefinido porque a sua camada de origem '(nome)' mudou — defina-o novamente na etapa Harmonização."
    A variável a partir da qual o raster de referência foi construído foi editada ou substituída. Defina o raster de referência de novo na etapa `Harmonização <risk-harmonization_>`_.

"O raster de referência foi redefinido porque a sua camada de origem '(nome)' foi removida — defina-o novamente na etapa Harmonização."
    O mesmo, depois que a variável foi removida.

"Não foi possível exibir '(chave)' no mapa: (erro)"
    A camada não pôde ser desenhada. O motivo vem depois da mensagem.

"Não foi possível excluir os arquivos: (erro)"
    A variável foi removida do projeto, mas o arquivo dela não pôde ser excluído. O motivo vem depois da mensagem.

"Nenhum projeto ativo — conclua primeiro a etapa Área de interesse."
    Nenhum projeto está aberto. Selecione uma área na etapa `Área de interesse <risk-aoi_>`_, ou abra um projeto.

.. _risk-harmonization:

Harmonização
------------

As variáveis de origem vêm de lugares diferentes: cada uma tem seu próprio sistema de referência de coordenadas (SRC), tamanho de pixel e extensão, e algumas são arquivos vetoriais. Um modelo só consegue ler camadas que se sobrepõem pixel a pixel. A etapa **Harmonização** leva todas as variáveis de origem para uma única grade, a *grade de referência*: o mesmo SRC, o mesmo tamanho de pixel e a mesma extensão. Os rasters são reprojetados e reamostrados para essa grade, e as camadas vetoriais são rasterizadas nela. O resultado são as *variáveis harmonizadas*, usadas pelas etapas seguintes.

Abra a etapa **Harmonização** do painel **Fluxo de trabalho**. Ela fica bloqueada até o projeto ter uma variável: "Adicione primeiro pelo menos uma variável" (consulte `Variáveis <risk-variables_>`_). Depois disso, a etapa mostra a contagem dos rasters harmonizados e derivados do projeto, por exemplo "3 rasters".

A etapa se lê de cima para baixo:

-   uma linha de ajuda com um ícone de informação, que abre **Sobre a harmonização**;
-   o botão **REFERÊNCIA**, que indica a grade de referência e abre o formulário dela;
-   a lista **Variáveis**, com uma linha por variável de origem e o respectivo status de harmonização; e
-   o botão **Harmonizar N pendentes**, exibido enquanto pelo menos uma camada ainda precisar de harmonização.

.. shot: harmonization-list | The Harmonization step of the demo project martinique after the harmonization: the REFERENCE button reading "forest_tmf · EPSG:5490 · 30 m", the Variables (10) list with forest_tmf 2001 (with its "ref" chip), 2010 and 2020, subj, altitude, slope, roads, rivers, towns (2010) and protected_area, all "ready" with their map, details and delete icons. Crop to the Workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/harmonization-list.png
    :alt: A etapa Harmonização com a grade de referência definida e a maioria das variáveis harmonizadas

.. _risk-harmonization-reference:

A grade de referência
^^^^^^^^^^^^^^^^^^^^^

A grade de referência é definida por um raster do projeto, o *raster de referência*, reprojetado para o SRC e o tamanho de pixel que você escolher. Essa cópia reprojetada fixa as três propriedades que todas as camadas harmonizadas passam a compartilhar: o SRC, o tamanho de pixel e a extensão.

Enquanto nenhuma referência estiver definida, o botão **REFERÊNCIA** fica laranja e mostra "Não definida — escolha um raster e um CRS", e nada pode ser harmonizado. Depois de definida, ele resume a escolha, por exemplo "forest_tmf · EPSG:5490 · 30 m".

Definir a referência
""""""""""""""""""""

.. shot: harmonization-reference | The "Reference & projection" dialog of the demo project: Reference raster = forest_tmf_2001, EPSG = EPSG:32620 (filled by the crosshairs icon, with its tooltip "Suggest the UTM zone of the reference raster" visible), Resolution (m) = 30, and the Cancel and Set reference buttons.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/harmonization-reference.png
    :alt: A caixa de diálogo Referência e projeção com um raster, um código EPSG e uma resolução

1.  Selecione o botão **REFERÊNCIA**. A caixa de diálogo **Referência e projeção** é aberta.
2.  Escolha o **Raster de referência**. Escolha a camada cujo detalhe espacial é o mais importante, em geral a camada de cobertura florestal da qual o alvo de desmatamento é derivado.
3.  Informe o código **EPSG** do SRC de análise, ou selecione o ícone de mira no campo para preencher a zona Universal Transversa de Mercator (UTM) do raster.
4.  Confira a **Resolução (m)**.
5.  Selecione **Definir referência**. A caixa de diálogo é fechada e o botão mostra "Definindo a grade de referência…" enquanto o raster é reprojetado. O formulário não pode ser aberto e nada pode ser harmonizado até a reprojeção terminar.

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Opção
        -   O que faz
    *   -   **Raster de referência**
        -   O raster que define a grade. A lista traz todas as variáveis raster do projeto, com o nome que têm no projeto (uma camada com ano termina com ele, por exemplo ``forest_tmf_2010``). As variáveis vetoriais não são listadas. O raster precisa estar no disco: uma camada que ainda está na nuvem tem de ser baixada antes em `Variáveis <risk-variables_>`_. Sem valor padrão.
    *   -   **EPSG**
        -   O SRC da grade, como um código EPSG com ou sem o prefixo (``5490`` ou ``EPSG:5490``). Vazio por padrão: escolher um raster nunca o preenche. O ícone de mira ("Sugerir a zona UTM do raster de referência") lê o raster e escreve o código da zona UTM dele, que você ainda pode editar. Use um SRC projetado em metros.
    *   -   **Resolução (m)**
        -   O tamanho de pixel de todas as camadas harmonizadas. Deve ser um número maior que zero. 30 por padrão. Quando um raster é escolhido, o campo assume o tamanho de pixel dessa camada, arredondado para o metro; ele continua editável.

Com um SRC geográfico (por exemplo EPSG:4326), o formulário mostra "… é um sistema geográfico, portanto o tamanho do pixel é lido em graus, não em metros. Um sistema projetado como UTM costuma ser o desejado." É apenas um aviso: a referência ainda pode ser definida.

O raster de referência é reprojetado com o método de reamostragem do seu tipo de raster (vizinho mais próximo para uma camada categórica, bilinear para uma contínua). Na lista **Variáveis**, a linha dele traz a etiqueta **ref**. O raster de referência é uma variável de origem como as outras: a linha dele ainda precisa ser harmonizada.

Alterar a referência
""""""""""""""""""""

Para alterar o raster, o SRC ou o tamanho de pixel, abra o formulário de novo pelo botão **REFERÊNCIA**: ele mostra a escolha atual. Selecione **Definir referência** para aplicar a nova.

Uma nova referência desloca a grade, de modo que as camadas harmonizadas na antiga deixam de se encaixar:

-   Toda linha cuja camada harmonizada não está na nova grade volta a "pendente", e **Harmonizar N pendentes** passa a contá-la de novo. Os arquivos antigos ficam no disco até a camada ser harmonizada novamente, o que os sobrescreve.
-   A camada harmonizada de uma linha assim não pode mais ser adicionada ao mapa nem removida até ser harmonizada novamente.
-   As `camadas derivadas <risk-derived_>`_ não acompanham a mudança: continuam "pronto" na grade antiga. Crie-as de novo depois que as entradas delas estiverem harmonizadas.
-   Os conjuntos de dados, as amostras e os modelos construídos na grade antiga também não são atualizados.

.. attention::

    Defina a referência antes de harmonizar um projeto grande e altere-a somente quando necessário: todas as camadas têm de ser harmonizadas novamente, e todas as camadas derivadas criadas de novo.

Editar a variável de origem que está por trás da referência em `Variáveis <risk-variables_>`_ limpa a referência: "O raster de referência foi redefinido porque a sua camada de origem '…' mudou — defina-o novamente na etapa Harmonização."

.. _risk-harmonization-list:

A lista de variáveis
^^^^^^^^^^^^^^^^^^^^

A lista **Variáveis** tem uma linha por variável de origem que a etapa processa: todos os rasters e todas as variáveis vetoriais ativas.

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Parte da linha
        -   Descrição
    *   -   **Nome**
        -   O nome da variável, a etiqueta **ref** no raster de referência e, abaixo do nome, o tipo e a origem: "raster" ou "vector", seguido de **local** (o arquivo está no disco) ou **nuvem** (a camada ainda está no Google Earth Engine (GEE)).
    *   -   **Ano**
        -   O ano de uma variável que tem ano; caso contrário, vazio.
    *   -   **Status**
        -   O status de harmonização da linha (veja abaixo).
    *   -   **Harmonizar**
        -   Harmoniza somente esta variável. Exibido em toda linha que não está "pronto"; disponível nas linhas "pendente" e "não baixada" depois que uma referência é definida.
    *   -   **Mostrar no mapa** / **Remover do mapa**
        -   Adiciona a camada harmonizada ao mapa ou a retira dele. A camada recebe o prefixo ``[H]`` na lista de camadas do mapa, e a legenda dela é adicionada junto. Disponível nas linhas "pronto"; nas demais, só é possível retirar uma camada que já esteja no mapa.
    *   -   **Detalhes**
        -   Abre os detalhes da linha (consulte `A caixa de diálogo Detalhes <risk-harmonization-details_>`_). Sempre disponível.
    *   -   **Excluir**
        -   Remove a camada harmonizada (consulte `Remover uma camada harmonizada <risk-harmonization-remove_>`_). Disponível nas linhas "pronto".

Os valores de status:

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Status
        -   Significado
    *   -   "pronto"
        -   A variável está harmonizada na grade de referência atual.
    *   -   "pendente"
        -   A variável precisa de harmonização: nunca foi harmonizada, nenhuma referência está definida, a referência mudou, a variável foi editada em `Variáveis <risk-variables_>`_, o tipo de raster ou o método de rasterização dela já não corresponde à camada harmonizada, ou a camada é categórica e foi harmonizada por uma versão do aplicativo que não armazenava as categorias.
    *   -   "não baixada"
        -   A variável ainda está na nuvem. Harmonizá-la faz o download primeiro.
    *   -   "em execução"
        -   Uma execução está trabalhando na variável.
    *   -   "verificando…"
        -   O aplicativo está lendo os arquivos para decidir. Isso só acontece em projetos harmonizados com uma versão anterior do aplicativo; enquanto isso, "Verificando quais camadas precisam de harmonização…" aparece abaixo da lista.

Como as variáveis são harmonizadas
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/harmonization.gif
    :alt: Uma grade de referência cai sobre um raster categórico, um raster contínuo e linhas vetoriais; as células categóricas copiam a classe mais próxima, as contínuas misturam os valores e as células que as linhas cruzam recebem um único valor; os três resultados se empilham, alinhados célula por célula

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Variável
        -   Tratamento
    *   -   Raster categórico
        -   Reprojetado para a grade de referência com reamostragem por vizinho mais próximo, para que nenhum valor de classe novo seja inventado. Os valores distintos do resultado são então lidos e armazenados como as categorias da camada, necessárias para o treinamento de modelos.
    *   -   Raster contínuo
        -   Reprojetado para a grade de referência com reamostragem bilinear.
    *   -   Vetor, **Método de rasterização** binary
        -   Reprojetado para o SRC de referência e gravado na grade: 1 onde há uma feição, 0 no restante. O resultado é registrado como uma camada contínua.
    *   -   Vetor, **Método de rasterização** unique
        -   Reprojetado para o SRC de referência e gravado na grade com um valor por feição, numerado a partir de 1 na ordem do arquivo, e 0 no restante. O resultado é uma camada categórica. O arquivo pode conter no máximo 255 feições.

O tipo de raster e o método de rasterização são propriedades da variável de origem, definidas em `Variáveis <risk-variables_>`_. Um raster mantém o próprio tipo de dado. Uma variável vetorial inativa não é harmonizada e não tem linha.

Harmonizar as variáveis
^^^^^^^^^^^^^^^^^^^^^^^

Para harmonizar tudo o que precisa:

1.  Defina a referência (consulte `A grade de referência <risk-harmonization-reference_>`_).
2.  Selecione **Harmonizar N pendentes** abaixo da lista. O número conta as linhas que estão "pendente", "não baixada" ou "verificando…".
3.  Aguarde a execução. O botão e as linhas em que ela trabalha mostram uma ampulheta, e a tarefa "Harmonizando variáveis" informa o progresso (consulte `A janela do aplicativo <risk-window_>`_). Você pode continuar usando as outras etapas.

A execução primeiro baixa todas as variáveis que ainda estão na nuvem, depois verifica cada camada no disco e processa apenas as que precisam: primeiro os rasters, depois os vetores. Uma camada que já está na grade de referência é ignorada. Um arquivo de origem mais recente que a sua camada harmonizada (por exemplo, baixado de novo) é harmonizado novamente, mesmo que a linha dele mostrasse "pronto". Cada camada é salva no projeto assim que fica pronta, de modo que uma execução que falha mantém as camadas concluídas antes da falha.

Para harmonizar uma única variável, selecione o ícone **Harmonizar** da linha dela. Somente essa variável é baixada, se necessário, e harmonizada; a tarefa leva o nome dela, por exemplo "Harmonizando forest_tmf_2010".

Só uma execução trabalha por vez: enquanto ela roda, os outros ícones **Harmonizar** ficam indisponíveis. Quando todas as linhas estão "pronto", o botão **Harmonizar N pendentes** desaparece.

Para harmonizar de novo uma camada "pronto", remova a camada harmonizada dela (consulte `Remover uma camada harmonizada <risk-harmonization-remove_>`_): a linha volta a "pendente".

.. note::

    Harmonize novamente sempre que adicionar ou editar uma variável de origem. Somente as camadas novas ou editadas são processadas.

.. _risk-harmonization-details:

A caixa de diálogo Detalhes
^^^^^^^^^^^^^^^^^^^^^^^^^^^

Selecione o ícone **Detalhes** de uma linha para abrir uma caixa de diálogo somente leitura, cujo título é o nome e o ano da camada. Feche-a com **Fechar**.

.. shot: harmonization-details | The details dialog of the harmonized forest_tmf 2010 row of the demo project, titled "Layer details — forest_tmf (2010)", with Source layer, the catalogue parameters, Visualization parameters, Target CRS = EPSG:5490, Resolution = 30.0, Resampling method = nearest, Matches the current reference grid = Yes, Processing steps = reprojected_matched and File path.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/harmonization-details.png
    :alt: A caixa de diálogo de detalhes de uma camada harmonizada

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Campo
        -   Conteúdo
    *   -   **Camada de origem**
        -   A variável de origem a partir da qual a camada é feita.
    *   -   Parâmetros
        -   Para uma variável predefinida, um campo por parâmetro com que ela foi adicionada.
    *   -   **Parâmetros de visualização**
        -   Para uma variável predefinida: **Padrão do catálogo** ou **Personalizado**.
    *   -   **SRC de destino** e **Resolução**
        -   O SRC e o tamanho de pixel da camada harmonizada.
    *   -   **Método de reamostragem**
        -   O método com que a camada foi reamostrada. Antes de a camada ser harmonizada, o método que será usado, por exemplo "Vizinho mais próximo (padrão para categórico)". Vazio ("—") para um vetor, que é rasterizado, não reamostrado.
    *   -   **Corresponde à grade de referência atual**
        -   **Sim** quando a camada está na grade atual, **Não** quando a referência mudou desde então, ou o motivo pelo qual a camada está desatualizada: "Desatualizada: o tipo de raster mudou desde a harmonização" ou "Desatualizada: faltam suas categorias (harmonizada por uma versão anterior)".
    *   -   **Etapas de processamento**
        -   "Reprojeção para a grade de referência" para um raster, "Rasterização" para um vetor.
    *   -   **Caminho do arquivo**
        -   O arquivo harmonizado no disco.

Um campo sem nada a mostrar exibe "—", o que acontece com a maioria deles antes de a variável ser harmonizada.

.. _risk-harmonization-remove:

Remover uma camada harmonizada
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

1.  Selecione o ícone **Excluir** de uma linha "pronto". A caixa de diálogo **Remover variável harmonizada?** é aberta.
2.  Para excluir também o raster, selecione a caixa de seleção **Excluir também o arquivo do disco (…)**, que indica o tamanho (**Excluir também os N arquivos do disco (…)** quando a camada tem vários arquivos). Os arquivos envolvidos são listados abaixo da mensagem. Sem ela, o arquivo fica no disco e é sobrescrito na próxima vez que a variável for harmonizada.
3.  Selecione **Remover**, ou **Cancelar** para manter a camada.

A camada sai do projeto, do mapa e da legenda, e a linha dela volta a "pendente". A variável de origem não é alterada. Qualquer conjunto de dados, amostra ou modelo que use a camada tem de ser construído de novo.

Quando o arquivo não pode ser excluído, a caixa de diálogo não tem caixa de seleção e explica o motivo: "O arquivo também é usado por '…' e será mantido." (outra variável ou a referência aponta para o mesmo arquivo) ou "O arquivo está fora da pasta deste projeto (…) e será mantido: apenas arquivos criados pelo aplicativo são excluídos."

O que é gravado no disco
^^^^^^^^^^^^^^^^^^^^^^^^

Todos os arquivos são GeoTIFFs na pasta do projeto (consulte `Projeto <risk-project_>`_):

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Camada
        -   Arquivo
    *   -   Raster de referência
        -   ``data/<name>_reprojected_<year>.tif``
    *   -   Raster harmonizado
        -   ``data/<name>_reprojected_matched_<year>.tif``
    *   -   Vetor rasterizado
        -   ``data_raw/<name>_<year>.tif``

Uma camada sem ano não tem a parte ``_<year>``. O arquivo do projeto registra cada camada harmonizada com a respectiva grade e é salvo depois de cada camada.

Mensagens comuns
^^^^^^^^^^^^^^^^

"Adicione primeiro variáveis na etapa Variáveis."
    O projeto não tem nenhuma variável de origem. Adicione pelo menos uma em `Variáveis <risk-variables_>`_.

"Escolha um raster de referência."
    O formulário foi enviado, ou o ícone de mira foi selecionado, sem um **Raster de referência**. Escolha um.

"Informe um código EPSG para a grade de análise."
    O campo **EPSG** está vazio. Informe um código ou selecione o ícone de mira para obter a zona UTM.

"… não é um sistema de coordenadas que possamos resolver. Informe um código EPSG como 32618."
    O campo **EPSG** não contém um código conhecido. Corrija-o.

"O tamanho do pixel deve ser um número maior que zero."
    Corrija o campo **Resolução (m)**.

"Baixe a camada na etapa Variáveis antes de calcular a UTM automaticamente."
    O raster escolhido ainda não tem arquivo para ler. Baixe-o em `Variáveis <risk-variables_>`_ e selecione o ícone de mira novamente.

"Falha na UTM automática: …"
    Não foi possível ler o raster para encontrar a zona UTM dele. A mensagem termina com a causa. Você ainda pode informar o código EPSG manualmente.

"Uma grade de referência já está sendo definida — aguarde a conclusão e tente novamente."
    O formulário foi enviado enquanto uma referência anterior ainda estava sendo reprojetada. Aguarde até o botão **REFERÊNCIA** mostrar a nova grade e então abra o formulário de novo.

"Não foi possível definir o raster de referência: …"
    Não foi possível reprojetar o raster; a mensagem termina com a causa. A referência anterior, se houver, é mantida. Verifique se o raster foi baixado (a linha dele mostra **local**) e se o arquivo ainda existe.

"Falha na harmonização: …"
    A execução parou em uma camada; a mensagem termina com a causa. As camadas concluídas antes disso continuam "pronto". Duas causas vêm do próprio aplicativo:

    -   "Cannot rasterize with mode='unique': … features found, but unique mode only supports up to 255 unique values." Edite a variável vetorial em `Variáveis <risk-variables_>`_ e defina o **Método de rasterização** dela como binary, ou reduza o arquivo a no máximo 255 feições.
    -   "Reprojection of '…' produced an all-nodata raster (…) from a valid input (…). The output was not registered; re-run the processing step." A camada harmonizada saiu vazia e não foi adicionada ao projeto. Harmonize a variável novamente.

"Algumas camadas categóricas foram harmonizadas antes de o aplicativo salvar suas categorias, que agora o treinamento de modelos exige: …. Harmonize-as novamente."
    Exibida abaixo da lista em um projeto criado com uma versão anterior. As camadas citadas estão "pendente": selecione **Harmonizar N pendentes**.

"O raster de referência foi redefinido porque a sua camada de origem '…' mudou — defina-o novamente na etapa Harmonização."
    A variável de origem que está por trás da referência foi editada em `Variáveis <risk-variables_>`_. Defina a referência de novo e depois harmonize.

"Não foi possível excluir os arquivos: …"
    A camada foi removida do projeto, mas o arquivo dela não pôde ser excluído. A mensagem termina com a causa.

"Não foi possível exibir '…' no mapa: …"
    Não foi possível adicionar a camada ao mapa; a mensagem termina com a causa. Verifique se o arquivo dela ainda existe ou harmonize a variável novamente.

.. _risk-derived:

Camadas derivadas
-----------------

Algumas das camadas de que um modelo de risco precisa não são dados de origem: elas são calculadas a partir de outras camadas. A etapa **Camadas derivadas** as constrói a partir das variáveis harmonizadas. Ela oferece quatro operações: duas *detecções de mudanças*, que comparam uma camada em dois anos (por exemplo, a floresta perdida entre 2001 e 2010, o alvo habitual de um modelo de desmatamento), e duas *transformadas de distância*, que medem a distância até uma feição (por exemplo, a distância até a borda da floresta ou até a estrada mais próxima). As camadas derivadas ficam na grade de referência e podem ser usadas em um `conjunto de dados <risk-dataset_>`_ como qualquer variável harmonizada.

Abra a etapa **Camadas derivadas** do painel **Fluxo de trabalho**. Ela fica bloqueada até que uma variável seja harmonizada: "Harmonize primeiro as variáveis" (consulte `Harmonização <risk-harmonization_>`_). Depois disso, a etapa mostra a contagem das suas camadas, por exemplo "2 saídas".

A etapa contém uma linha de ajuda com um ícone de informação, que abre **Sobre as operações de camadas derivadas**, o botão **Nova camada derivada** e a lista **Variáveis derivadas**.

.. shot: derived-list | The Derived layers step of the demo project: the New derived layer button and the Derived variables (7) list with loss_forest_tmf_2001_2010 and loss_forest_tmf_2010_2020 (no year), forest_tmf_edge (2001), forest_tmf_edge (2010), roads_dist, rivers_dist and towns_dist (2010), all "ready" with their map, details and delete icons. Crop to the Workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/derived-list.png
    :alt: A etapa Camadas derivadas com quatro camadas prontas e uma em execução

.. _risk-derived-operations:

As quatro operações
^^^^^^^^^^^^^^^^^^^

.. list-table::
    :header-rows: 1
    :widths: 28 36 36

    *   -   Operação
        -   Finalidade
        -   Entradas
    *   -   **Perda — detecção de mudanças**
        -   Marca onde algo presente no ano inicial desapareceu no ano final, por exemplo o desmatamento entre dois anos de cobertura florestal.
        -   Duas camadas com ano: a inicial e a final.
    *   -   **Ganho — detecção de mudanças**
        -   Marca onde algo ausente no ano inicial está presente no ano final, por exemplo a regeneração.
        -   Duas camadas com ano: a inicial e a final.
    *   -   **Borda — distância até a borda da máscara**
        -   Para cada pixel dentro de uma máscara, a distância até a borda da máscara. Em uma máscara de floresta, é a distância até a borda da floresta.
        -   Uma camada harmonizada ou derivada.
    *   -   **Distância — distância até a máscara**
        -   Para cada pixel fora de uma máscara, a distância até o pixel mais próximo da máscara. Em estradas, rios ou cidades, é a distância até a estrada, o rio ou a cidade mais próximos.
        -   Uma camada harmonizada ou derivada.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/derived.gif
    :alt: Um retângulo de floresta em 2001 perde um canto e ganha uma faixa em 2010; a camada de perda tem dados dentro da floresta de 2001 e marca o canto perdido, a camada de ganho tem dados fora dela e marca a faixa que voltou a crescer; a transformação de borda mede para dentro a partir da borda da floresta, a de distância para fora a partir das estradas e das cidades

As quatro esperam *máscaras de presença*: camadas em que 1 significa presente e 0 significa ausente. O aplicativo não verifica os valores das entradas: cabe a você escolher camadas adequadas.

Detecção de mudanças: perda e ganho
"""""""""""""""""""""""""""""""""""

As duas entradas devem ser máscaras de presença da mesma coisa em dois anos diferentes, da mesma fonte ou de duas fontes. A saída é uma camada categórica com três valores:

.. list-table::
    :header-rows: 1
    :widths: 16 42 42

    *   -   Valor
        -   Perda
        -   Ganho
    *   -   1 (evento)
        -   Presente no início, ausente no fim.
        -   Ausente no início, presente no fim.
    *   -   0 (estável)
        -   Presente nos dois anos.
        -   Ausente nos dois anos.
    *   -   255 (sem dados)
        -   Todo o resto: ausente no início, ou sem dados em uma das camadas.
        -   Todo o resto: presente no início, ou sem dados em uma das camadas.

A saída recebe o nome da operação, da entrada e dos dois anos: ``loss_forest_tmf_2001_2010``. Com entradas de nomes diferentes, os dois são mantidos: ``loss_<start>_<start year>_<end>_<end year>``. Uma camada de mudança não tem ano próprio.

Transformadas de distância: borda e distância
"""""""""""""""""""""""""""""""""""""""""""""

A entrada é uma máscara de presença. A saída é uma camada contínua de distâncias em números inteiros, medidas nas unidades do SRC de referência (metros com um SRC projetado):

-   **Borda — distância até a borda da máscara** dá, dentro da máscara (valor 1), a distância até o pixel de valor 0 mais próximo. Os pixels de valor 0 recebem 0.
-   **Distância — distância até a máscara** dá, fora da máscara, a distância até o pixel de valor 1 mais próximo. Os pixels de valor 1 recebem 0.

A saída recebe o nome da entrada e da operação, ``forest_tmf_edge`` ou ``roads_dist``, e mantém o ano da entrada: a lista mostra "forest_tmf_edge (2001)".

.. _risk-derived-create:

Criar uma camada derivada
^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: derived-dialog-loss | The "New derived layer" dialog of the demo project with Operation = Loss — change detection and its hint, Start layer = forest_tmf_2001, End layer = forest_tmf_2010, the italic help text under them, the line "Will be created as 'loss_forest_tmf_2001_2010'." and the Cancel and Add buttons.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/derived-dialog-loss.png
    :alt: A caixa de diálogo Nova camada derivada configurada para uma perda florestal entre 2001 e 2010

1.  Selecione **Nova camada derivada**. A caixa de diálogo de mesmo nome é aberta.
2.  Escolha a **Operação**. Os campos abaixo dela mudam conforme a operação.
3.  Escolha a camada ou as camadas de entrada.
4.  Confira o nome na última linha: "Será criada como '…'." O nome é montado a partir das entradas e não pode ser editado.
5.  Selecione **Adicionar**. A caixa de diálogo é fechada e a camada aparece imediatamente na lista com o status "em execução".

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Opção
        -   O que faz
    *   -   **Operação**
        -   Uma das `quatro operações <risk-derived-operations_>`_. **Perda — detecção de mudanças** por padrão. Uma dica abaixo do campo resume a operação escolhida.
    *   -   **Camada inicial**
        -   Somente perda e ganho. A máscara no ano mais antigo. A lista traz as camadas raster harmonizadas e derivadas que têm ano, em ordem alfabética, com o ano no nome (por exemplo ``forest_tmf_2001``). Sem valor padrão.
    *   -   **Camada final**
        -   Somente perda e ganho. A máscara no ano mais recente, da mesma lista. Deve ser outra camada, e o ano dela deve ser posterior ao da camada inicial. Sem valor padrão.
    *   -   **Variável harmonizada**
        -   Somente borda e distância. A máscara a partir da qual medir. A lista traz todas as camadas harmonizadas e derivadas do projeto. Sem valor padrão.

.. shot: derived-dialog-dist | The "New derived layer" dialog with Operation = Distance — distance to mask and its hint, Harmonized variable = roads with its hint "Input — a binary (0/1) mask, e.g. forest cover or roads.", and the line "Will be created as 'roads_dist'."

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/derived-dialog-dist.png
    :alt: A caixa de diálogo Nova camada derivada configurada para uma distância até as estradas

Enquanto as entradas estiverem incompletas ou não forem válidas, a última linha mostra "Selecione entradas válidas para ver o nome da saída.", e **Adicionar** exibe a mesma mensagem em vermelho em vez de criar a camada. Para uma perda ou um ganho, é o que acontece quando as duas camadas são a mesma ou quando o ano inicial não é anterior ao ano final.

A caixa de diálogo é fechada com **Cancelar** ou com a tecla Esc; selecionar fora dela não a fecha. Cada abertura começa com o formulário vazio.

Várias camadas derivadas podem ser calculadas ao mesmo tempo: abra a caixa de diálogo de novo enquanto outras estão em execução. Só a mesma camada não pode ser iniciada duas vezes ("'…' já está sendo criada.").

Criar uma camada novamente
""""""""""""""""""""""""""

Uma camada derivada não é recalculada quando as entradas dela mudam. Depois de harmonizar uma entrada de novo, ou depois de alterar a grade de referência, a camada mantém o status "pronto" com o conteúdo antigo. Para atualizá-la, crie-a de novo com a mesma operação e as mesmas entradas: o nome é o mesmo, então a nova camada substitui a antiga.

-   Para uma perda ou um ganho que já existe, o aplicativo pergunta antes, porque a camada costuma ser o alvo de um modelo: **Substituir o existente?**, "'…' já existe e será substituído. Continuar?". Selecione **Substituir** para calculá-la de novo, ou **Cancelar**.
-   Uma camada de borda ou de distância é substituída sem pergunta.

As duas entradas de uma perda ou de um ganho precisam estar na mesma grade: quando uma delas ainda está em uma grade de referência anterior, a execução falha e informa isso (consulte `Mensagens comuns <risk-derived-messages_>`_).

.. _risk-derived-list:

A lista de camadas derivadas
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

A lista **Variáveis derivadas** mostra as camadas derivadas do projeto e, em seguida, as camadas que estão sendo calculadas nesta sessão. Quando está vazia, ela mostra "Nenhuma variável derivada ainda."

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Parte da linha
        -   Descrição
    *   -   **Nome**
        -   O nome da camada, com o ano entre parênteses quando ela tem um, e abaixo dele a variável de origem à qual ela remonta (para uma perda ou um ganho, que não têm ano, a primeira camada da variável inicial: ``forest_tmf_2001`` tanto para ``loss_forest_tmf_2001_2010`` quanto para ``loss_forest_tmf_2010_2020``), ou **desconhecida** quando nenhuma variável de origem corresponde.
    *   -   **Ano**
        -   O ano herdado da entrada de uma camada de borda ou de distância. Vazio para uma perda ou um ganho.
    *   -   **Status**
        -   "em execução" enquanto a camada é calculada, "pronto" quando ela passa a fazer parte do projeto, "falhou" quando a execução parou por um erro.
    *   -   **Mostrar no mapa** / **Remover do mapa**
        -   Adiciona a camada ao mapa com a legenda dela, ou a retira dele. A camada recebe o prefixo ``[D]`` na lista de camadas do mapa. O ícone é uma ampulheta enquanto a camada carrega.
    *   -   **Detalhes**
        -   Abre os detalhes da camada (veja abaixo).
    *   -   **Excluir**
        -   Remove a camada (consulte `Excluir uma camada derivada <risk-derived-delete_>`_).
    *   -   **Dispensar**
        -   Somente em uma linha "falhou": limpa a linha.

Uma linha "em execução" não tem ações: uma execução não pode ser cancelada. Uma linha "falhou" mostra o erro em vermelho abaixo dela, cortado em duas linhas; selecione **detalhes** para lê-lo por inteiro. As linhas em execução e com falha pertencem à sessão: elas somem quando o aplicativo é recarregado, enquanto as camadas "pronto" ficam salvas no projeto.

Cada execução também tem a sua própria tarefa, "Gerando a camada de mudança loss", "Gerando a camada de mudança gain" ou "Aplicando edge a '…'" (consulte `A janela do aplicativo <risk-window_>`_).

Os detalhes de uma camada derivada
""""""""""""""""""""""""""""""""""

Selecione o ícone **Detalhes** de uma linha "pronto". A caixa de diálogo somente leitura tem como título o nome da camada; feche-a com **Fechar**.

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Campo
        -   Conteúdo
    *   -   **Operação**
        -   A operação da qual a camada resulta.
    *   -   **Camadas de entrada**
        -   As duas camadas de uma perda ou de um ganho, cada uma com o seu ano, ou a variável de origem de uma camada de borda ou de distância.
    *   -   **Anos**
        -   Os dois anos de uma perda ou de um ganho, ou o ano de uma camada de borda ou de distância.
    *   -   **Etapas de processamento**
        -   As etapas pelas quais o arquivo passou, por exemplo "Reprojeção para a grade de referência, Borda — distância até a borda da máscara". Vazio ("—") para uma perda ou um ganho.
    *   -   **Caminho do arquivo**
        -   O arquivo da camada no disco.

.. _risk-derived-delete:

Excluir uma camada derivada
^^^^^^^^^^^^^^^^^^^^^^^^^^^

1.  Selecione o ícone **Excluir** da linha. A caixa de diálogo **Remover camada derivada?** é aberta.
2.  Para excluir também o raster, selecione a caixa de seleção **Excluir também o arquivo do disco (…)**. Sem ela, o arquivo fica no disco e é sobrescrito quando a camada for criada de novo.
3.  Selecione **Remover**, ou **Cancelar** para manter a camada.

A camada sai do projeto, do mapa e da legenda. Qualquer conjunto de dados, amostra ou modelo que a use tem de ser construído de novo. Como em `Harmonização <risk-harmonization-remove_>`_, a caixa de diálogo não tem caixa de seleção e explica o motivo quando o arquivo é compartilhado com outra camada ou está fora da pasta do projeto.

O que é gravado no disco
^^^^^^^^^^^^^^^^^^^^^^^^

Cada camada derivada é um GeoTIFF na pasta ``data`` do projeto (consulte `Projeto <risk-project_>`_):

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Camada
        -   Arquivo
    *   -   Perda ou ganho
        -   ``<layer name>.tif``, por exemplo ``loss_forest_tmf_2001_2010.tif``
    *   -   Borda ou distância
        -   O nome da entrada, as etapas de processamento dela, a operação e o ano: ``forest_tmf_reprojected_matched_edge_2001.tif``, ou ``<name>_rasterized_dist.tif`` para uma entrada vetorial sem ano

O arquivo do projeto é salvo cada vez que uma camada fica pronta.

.. _risk-derived-messages:

Mensagens comuns
^^^^^^^^^^^^^^^^

"Execute primeiro a etapa Harmonização."
    O projeto não tem nenhuma variável harmonizada. Harmonize pelo menos uma em `Harmonização <risk-harmonization_>`_.

"Selecione entradas válidas para ver o nome da saída."
    O formulário está incompleto, ou as duas camadas de uma perda ou de um ganho não combinam. Escolha duas camadas diferentes, sendo a camada inicial a do ano mais antigo.

"'…' já está sendo criada."
    A mesma camada ainda está em execução. Aguarde a linha dela mostrar "pronto" antes de criá-la de novo.

"Falha na detecção de mudanças: …"
    A execução de perda ou de ganho parou; a mensagem termina com a causa e fica abaixo da linha "falhou". Quando ela diz "'…' and '…' are not on the same grid — re-run Process so both layers are aligned to the base raster.", uma das duas entradas está em uma grade de referência anterior: harmonize as duas em `Harmonização <risk-harmonization_>`_ e depois crie a camada de novo.

"Falha ao criar a camada derivada: …"
    A execução de borda ou de distância parou; a mensagem termina com a causa e fica abaixo da linha "falhou". Selecione **Dispensar** para limpar a linha e depois crie a camada de novo.

"Não foi possível excluir os arquivos: …"
    A camada foi removida do projeto, mas o arquivo dela não pôde ser excluído. A mensagem termina com a causa.

"Não foi possível exibir '…' no mapa: …"
    Não foi possível adicionar a camada ao mapa; a mensagem termina com a causa. Verifique se o arquivo dela ainda existe ou crie a camada de novo.

.. _risk-dataset:

Conjunto de dados
-----------------

Um *conjunto de dados* é uma seleção nomeada de camadas com as quais um modelo treina e faz predições. Ele contém:

-   um *alvo*, a camada que o modelo aprende a prever; e
-   uma ou mais *variáveis preditoras*, as camadas que explicam o alvo (por exemplo a altitude, a declividade ou a distância até estradas, rios, cidades ou a borda da floresta).

Um conjunto de dados não armazena dados próprios. Ele apenas indica camadas do projeto, cada uma com o seu ano quando a camada existe para vários anos. Os valores são lidos dessas camadas mais tarde, quando um modelo é treinado (consulte `Treinar <risk-train_>`_) ou um mapa de risco é predito (consulte `Inferência <risk-inference_>`_).

Abra a etapa **Conjunto de dados** do fluxo de trabalho. Ela é desbloqueada quando o projeto tem uma camada harmonizada; até lá, fica esmaecida com o motivo "Harmonize primeiro as variáveis" (consulte `Harmonização <risk-harmonization_>`_). A linha no topo da etapa diz "Reúna as camadas com as quais um modelo aprende: um alvo (o que prever) e as variáveis preditoras." O botão de informação ao lado abre a ajuda **Sobre alvos e variáveis preditoras**.

.. shot: dataset-list | The Dataset step of the demo project martinique with two datasets in the Datasets list: calibration (subtitle "loss_forest_tmf_2001_2010 · 9 features", Feats 9, Year 2001, green "ready") and validation (subtitle "loss_forest_tmf_2010_2020 · 9 features", Year 2010), each with its Details, Edit, Duplicate and Delete icons; the New dataset button above the list. Crop to the workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/dataset-list.png
    :alt: A etapa Conjunto de dados com dois conjuntos de dados na lista

O alvo
^^^^^^

O alvo é uma camada binária em que 1 marca o evento e 0 marca a ausência de evento. O evento pode ser qualquer mudança mapeada dessa forma: desmatamento, degradação florestal, exploração seletiva de madeira ou uma área queimada, a partir do `catálogo <risk-variables-catalogue_>`_ ou dos seus próprios dados (consulte `Eventos diferentes do desmatamento <risk-background-events_>`_). Em um projeto de risco de desmatamento, o evento é o desmatamento: use uma camada de perda florestal criada em `Camadas derivadas <risk-derived_>`_ a partir de dois anos de cobertura florestal, na qual 1 é um pixel que perdeu a floresta entre os dois anos e 0 um pixel que a manteve.

.. important::

    O aplicativo lê 1 como o evento: nos modelos e nos pontos de amostra desenhados no mapa. Uma camada codificada ao contrário (1 = floresta que permanece) produz um mapa do oposto do risco.

Períodos e anos
^^^^^^^^^^^^^^^

O aplicativo não tem uma configuração separada para um período de calibração ou de validação. Um período é expresso pelas camadas e pelos anos que um conjunto de dados indica:

-   Uma camada que existe para dois ou mais anos é *temporal*. Ela é listada uma vez por ano, por exemplo "forest_tmf (2010)", e escolher uma entrada escolhe a camada daquele ano.
-   Uma camada sem ano, ou com um único ano, é *estática* e é listada apenas pelo nome (por exemplo "altitude").
-   Cada camada temporal de um conjunto de dados tem o seu próprio ano: o alvo e as variáveis preditoras não precisam compartilhar o mesmo.

Para treinar em um período e conferir o resultado em outro, crie um conjunto de dados por período, como sugere a ajuda da etapa: por exemplo, um conjunto de dados cujo alvo é a perda florestal do primeiro período, com as variáveis preditoras como estavam no início desse período, e um segundo conjunto de dados construído da mesma forma para o segundo período. Depois, treine um modelo no primeiro conjunto de dados, e faça a predição e a avaliação no segundo (consulte `Inferência <risk-inference_>`_ e `Avaliação <risk-evaluation_>`_).

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/dataset.gif
    :alt: Uma prateleira com as camadas do projeto por ano; um primeiro conjunto de dados indica a perda de floresta de 2001–2010 como alvo e a floresta de 2001, a borda da floresta de 2001, a altitude e a distância às estradas como variáveis preditoras; um segundo conjunto indica a perda de 2010–2020 e as camadas de 2010; um modelo treinado no primeiro e aplicado ao segundo dá o mapa de risco de 2010

.. tip::

    Dê a cada conjunto de dados o nome do seu período, por exemplo ``calibration`` e ``validation``. O nome do conjunto de dados é o que as etapas **Treinar** e **Inferência** listam.

A lista de conjuntos de dados
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

A lista **Conjuntos de dados** tem uma linha por conjunto de dados. O cabeçalho mostra o número de conjuntos de dados, e a seta ao lado recolhe ou expande a lista. Uma lista vazia mostra "Nenhum conjunto de dados registrado ainda."

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Coluna
        -   Descrição
    *   -   **Nome**
        -   O nome do conjunto de dados. A linha abaixo dele traz o alvo e o número de variáveis preditoras, por exemplo "forest_loss · 6 variáveis".
    *   -   **Vars**
        -   O número de variáveis preditoras.
    *   -   **Ano**
        -   O ano do conjunto de dados: o ano do alvo quando o alvo é temporal; caso contrário, o ano das variáveis preditoras temporais quando todas usam o mesmo. A célula fica vazia quando nenhuma camada temporal é usada, ou quando o alvo é estático e as variáveis preditoras usam anos diferentes.
    *   -   **Status**
        -   Sempre "pronto": um conjunto de dados pode ser usado assim que é salvo.
    *   -   **Ações**
        -   Da esquerda para a direita: **Detalhes**, **Editar**, **Duplicar** e **Excluir**. Passe o cursor sobre um ícone para ver o nome dele.

.. _risk-dataset-create:

Criar um conjunto de dados
^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: dataset-form | The "New dataset" dialog of the demo project: Target variable = loss_forest_tmf_2001_2010 with its hint, Feature variables showing the nine chips of the calibration dataset (forest_tmf (2001), forest_tmf_edge (2001), subj, altitude, slope, roads_dist, rivers_dist, towns_dist, protected_area) with the menu open so that a temporal layer shows one entry per year and the other years of an already chosen layer are greyed out, Dataset name = calibration with the line "Will be saved as 'calibration'.", and the Cancel and Add buttons. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/dataset-form.png
    :alt: A caixa de diálogo Novo conjunto de dados com um alvo, nove variáveis preditoras e um nome

1.  Selecione **Novo conjunto de dados**. A caixa de diálogo **Novo conjunto de dados** é aberta.
2.  Escolha a **Variável alvo**.
3.  Escolha uma ou mais **Variáveis preditoras**. Cada escolha vira uma etiqueta; selecione o X de uma etiqueta para removê-la.
4.  Confira o **Nome do conjunto de dados** ou digite o seu.
5.  Selecione **Adicionar**. O conjunto de dados é salvo imediatamente no projeto e aparece na lista.

Selecione **Cancelar** ou pressione a tecla Esc para fechar a caixa de diálogo sem criar nada. Selecionar fora da caixa de diálogo não a fecha.

.. list-table::
    :header-rows: 1
    :widths: 22 48 30

    *   -   Campo
        -   O que faz
        -   Padrão e limites
    *   -   **Variável alvo**
        -   A camada que o modelo prevê: "O que o modelo prediz — uma máscara binária em que 1 = evento (p. ex. desmatamento)." O menu lista todas as camadas harmonizadas e derivadas do projeto, uma camada temporal uma vez por ano, do ano mais recente para o mais antigo.
        -   Vazio. Obrigatório. Uma única camada.
    *   -   **Variáveis preditoras**
        -   As camadas preditoras: "Camadas preditoras que o modelo usa para explicar o alvo." O menu lista as mesmas camadas, sem a camada escolhida como alvo (em qualquer dos anos dela).
        -   Vazio. Pelo menos uma. Uma camada é usada uma única vez: depois que um ano de uma camada temporal é escolhido, os outros anos dela ficam esmaecidos. Para mudar o ano, remova antes a etiqueta.
    *   -   **Nome do conjunto de dados**
        -   O nome com que o conjunto de dados é salvo e listado. A linha abaixo do campo o mostra: "Será salvo como 'dataset_1'."
        -   Sugerido como ``dataset_1``, ``dataset_2``… (o primeiro número livre). Obrigatório. Um nome já em uso é permitido, após uma confirmação (veja abaixo).

O aplicativo verifica o formulário quando **Adicionar** é selecionado. Um problema é mostrado em vermelho na parte inferior da caixa de diálogo, que permanece aberta para correções (consulte `Mensagens comuns <risk-dataset-messages_>`_). Em seguida, o aplicativo verifica se o arquivo de cada camada escolhida existe na pasta do projeto. Ele não compara as grades das camadas: use camadas que saem das etapas **Harmonização** e **Camadas derivadas**, que compartilham a grade do projeto.

Quando o nome já é usado por outro conjunto de dados, a linha abaixo de **Nome do conjunto de dados** avisa "'calibration' já existe — criar vai substituí-lo." Selecionar **Adicionar** abre então a caixa de diálogo **Substituir o existente?**: selecione **Substituir** para sobrescrever o conjunto de dados existente, ou **Cancelar** para voltar ao formulário e mudar o nome.

Variáveis preditoras categóricas
""""""""""""""""""""""""""""""""

O formulário não tem opção para camadas categóricas. Ser contínua ou categórica é uma propriedade da própria camada, definida quando a variável é adicionada ou harmonizada (consulte `Variáveis <risk-variables_>`_). A caixa de diálogo **Detalhes** do conjunto de dados lista quais das suas variáveis preditoras são categóricas.

Ver os detalhes
^^^^^^^^^^^^^^^

.. shot: dataset-details | The "Dataset details — calibration" dialog of the demo project with its four read-only fields: Target variable (the loss layer with its year), Feature variables (the nine features, comma-separated), Year = 2001, Categorical features = the forest layer, subj and protected_area; the Close button. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/dataset-details.png
    :alt: A caixa de diálogo de detalhes de um conjunto de dados com o alvo, as variáveis preditoras, o ano e as variáveis categóricas

Selecione **Detalhes** (o ícone de informação) em uma linha para abrir uma visualização somente leitura do conjunto de dados:

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Campo
        -   Conteúdo
    *   -   **Variável alvo**
        -   O alvo, seguido do ano entre parênteses quando a camada tem um.
    *   -   **Variáveis preditoras**
        -   As variáveis preditoras, separadas por vírgulas, cada uma seguida do ano quando tem um.
    *   -   **Ano**
        -   O ano do conjunto de dados, como na lista, ou "—" quando não há.
    *   -   **Variáveis categóricas**
        -   As variáveis preditoras cujo tipo é categórico, ou "—" quando não há nenhuma.

Selecione **Fechar** para sair da caixa de diálogo.

Editar um conjunto de dados
^^^^^^^^^^^^^^^^^^^^^^^^^^^

Um conjunto de dados pode ser editado a qualquer momento.

1.  Selecione **Editar** (o ícone de lápis) na linha do conjunto de dados. O formulário é aberto com o alvo e as variáveis preditoras do conjunto de dados.
2.  Altere a **Variável alvo** ou as **Variáveis preditoras**.
3.  Selecione **Salvar**.

O **Nome do conjunto de dados** não pode ser alterado: os modelos e as predições do projeto se referem a um conjunto de dados pelo nome. Para ter as mesmas camadas com outro nome, duplique o conjunto de dados.

.. note::

    Um alvo ou uma variável preditora que tenha sido removido do projeto depois disso não aparece no formulário e é deixado de fora quando o conjunto de dados é salvo. Quando o alvo não existe mais, o formulário mostra "Selecione uma variável alvo." até que um novo seja escolhido.

.. attention::

    Editar um conjunto de dados não treina de novo os modelos que foram treinados com ele. Treine-os novamente para usar as novas camadas (consulte `Treinar <risk-train_>`_).

Duplicar um conjunto de dados
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Duplicar é o jeito rápido de montar o conjunto de dados de outro período ou de testar outro conjunto de variáveis preditoras.

1.  Selecione **Duplicar** (o ícone de cópia) na linha do conjunto de dados. O formulário é aberto como um novo conjunto de dados com o mesmo alvo e as mesmas variáveis preditoras, e com o nome do original seguido de ``_copy`` (por exemplo ``calibration_copy``; depois ``_copy_2``, ``_copy_3``… quando esse nome já está em uso).
2.  Altere o alvo, as variáveis preditoras ou o nome.
3.  Selecione **Adicionar**.

Nada é criado até que **Adicionar** seja selecionado.

Excluir um conjunto de dados
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

1.  Selecione **Excluir** (o ícone de lixeira) na linha do conjunto de dados. A caixa de diálogo **Remover conjunto de dados?** pergunta "Remover o conjunto de dados 'calibration' deste projeto? Esta ação não pode ser desfeita."
2.  Selecione **Remover** para confirmar, ou **Cancelar** para manter o conjunto de dados.

Somente o conjunto de dados é removido do projeto. As camadas dele permanecem no projeto, e nenhum arquivo é excluído. Os modelos treinados com ele e as predições feitas com ele continuam nas respectivas listas, mas ainda se referem ao conjunto de dados pelo nome: não remova um conjunto de dados de que um modelo ou uma predição ainda precisa.

.. _risk-dataset-messages:

Mensagens comuns
^^^^^^^^^^^^^^^^

"Execute primeiro a etapa Harmonização."
    O projeto ainda não tem nenhuma camada harmonizada. Harmonize as variáveis em `Harmonização <risk-harmonization_>`_ e depois volte a esta etapa.

"O nome do conjunto de dados é obrigatório."
    O campo **Nome do conjunto de dados** está vazio. Digite um nome.

"Selecione uma variável alvo."
    Nenhum alvo foi escolhido, ou o alvo do conjunto de dados editado foi removido do projeto. Escolha uma camada em **Variável alvo**.

"Selecione pelo menos uma variável preditora."
    Nenhuma variável preditora foi escolhida. Uma variável preditora que acabou de ser escolhida como alvo é retirada das variáveis preditoras: escolha pelo menos uma outra camada em **Variáveis preditoras**.

"'…' já existe — criar vai substituí-lo."
    Outro conjunto de dados tem esse nome. Mude o nome para manter os dois, ou selecione **Adicionar** e depois **Substituir** para sobrescrever o existente.

"Variable '…' has no valid file path: …"
    Exibida como notificação depois que a caixa de diálogo é fechada: o arquivo dessa camada não está na pasta do projeto, e o conjunto de dados não é salvo. Gere a camada de novo na etapa de onde ela vem (`Harmonização <risk-harmonization_>`_ ou `Camadas derivadas <risk-derived_>`_) e depois crie o conjunto de dados novamente.

"Nenhum projeto ativo."
    Nenhum projeto está aberto. Abra ou crie um (consulte `Projeto <risk-project_>`_).

.. _risk-sampling:

Amostragem
----------

Um *desenho amostral* (ou *amostra*) é um conjunto salvo de localizações de pontos sorteados entre os pixels de uma camada raster. Ele armazena apenas onde os pontos estão. Os valores do alvo e das variáveis preditoras são lidos nesses pontos mais tarde, quando um modelo é treinado com a amostra e um conjunto de dados (consulte `Treinar <risk-train_>`_).

Três dos cinco modelos são ajustados com pontos de amostra e precisam de um desenho amostral: **GLM (Regressão logística)**, **Random Forest** e **iCAR (modelo espacial bayesiano)**. **Referência (JNR)** e **Janela móvel** usam todos os pixels e não precisam de nenhum, portanto esta etapa pode ser pulada para eles (consulte `Os modelos <risk-models_>`_).

Abra a etapa **Amostragem** do fluxo de trabalho. Ela é desbloqueada quando o projeto tem uma camada raster harmonizada; até lá, fica esmaecida com o motivo "Harmonize primeiro pelo menos uma variável raster" (consulte `Harmonização <risk-harmonization_>`_). A linha no topo da etapa diz "Sorteie uma amostra nomeada e persistente a partir de uma variável raster. As amostras podem ser selecionadas na etapa Treinar e adicionadas ao mapa." O botão de informação ao lado abre a ajuda **Sobre os tipos de amostra**.

.. shot: sampling-list | The Sampling step of the demo project with its one row in the Sample designs list: sample_2001_2010 (subtitle "stratified / deforisk", Points "20000 (0:10000, 1:10000)", green "ready", shown on the map so its map icon is highlighted); the New sampling design button above the list. Crop to the workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/sampling-list.png
    :alt: A etapa Amostragem com dois desenhos amostrais concluídos e um sendo gerado

A lista de amostras
^^^^^^^^^^^^^^^^^^^

A lista **Desenhos amostrais** tem uma linha por amostra do projeto, seguida das amostras que estão sendo geradas ou que falharam nesta sessão. O cabeçalho mostra o número de linhas, e a seta ao lado recolhe ou expande a lista. Uma lista vazia mostra "Nenhum desenho amostral gerado ainda."

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Coluna
        -   Descrição
    *   -   **Nome**
        -   O nome da amostra. A linha abaixo dele traz o desenho e, para uma amostra estratificada, a alocação, por exemplo "stratified / deforisk".
    *   -   **Pontos**
        -   O número de pontos sorteados. Uma amostra estratificada acrescenta a contagem por classe, por exemplo "20000 (0:10000, 1:10000)"; no máximo dez classes são listadas, e as demais são resumidas como "+3 outros". A célula mostra "…" até os pontos serem sorteados, e "—" para uma amostra que falhou antes disso.
    *   -   **Status**
        -   O estado da linha (veja a próxima tabela).
    *   -   **Ações**
        -   Para uma amostra concluída, da esquerda para a direita: **Mostrar no mapa** ou **Remover do mapa**, **Detalhes** e **Excluir**. Para uma linha com falha ou cancelada: **Dispensar**. Uma linha que ainda está sendo gerada não tem ação.

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Status
        -   Significado
    *   -   "em execução"
        -   Os pontos estão sendo sorteados, ou a amostra espera outra terminar de ler o raster dela: o aplicativo sorteia uma amostra por vez.
    *   -   "tiles…"
        -   Os pontos foram sorteados e salvos, e o número deles é mostrado. O aplicativo está construindo o arquivo usado para desenhá-los no mapa.
    *   -   "pronto"
        -   A amostra está salva no projeto e pode ser usada em **Treinar**.
    *   -   "falhou"
        -   Não foi possível gerar a amostra. O motivo é mostrado em vermelho abaixo da linha; selecione "detalhes" para lê-lo por inteiro. Selecione **Dispensar** (o X) para remover a linha. Nada foi adicionado ao projeto.
    *   -   "cancelado"
        -   O projeto foi fechado antes de a amostra começar. Selecione **Dispensar** para remover a linha.

.. _risk-sampling-create:

Criar um desenho amostral
^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: sampling-form-stratified | The "New sampling design" dialog of the demo project with Sampling design = stratified and its hint, Strata raster = loss_forest_tmf_2001_2010, Mask variable (optional) = forest_tmf (2001), Allocation = deforisk with its hint, the Adapt allocation to observed deforestation rate switch off, Number of samples = 10000 with the deforisk hint, Sample name = sample_2001_2010 with "Will be saved as 'sample_2001_2010'.", and the Advanced panel open on Random seed = 1234. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/sampling-form-stratified.png
    :alt: A caixa de diálogo Novo desenho amostral configurada para uma amostra estratificada com a alocação deforisk

1.  Selecione **Novo desenho amostral**. A caixa de diálogo **Novo desenho amostral** é aberta.
2.  Escolha o **Desenho amostral**: ``random``, ``stratified`` ou ``systematic``.
3.  Escolha o raster do qual os pontos são sorteados (**Raster de área** ou, para uma amostra estratificada, **Raster de estratos**) e, se necessário, uma **Variável de máscara (opcional)**.
4.  Defina as opções do desenho (veja as tabelas abaixo).
5.  Confira o **Nome da amostra** ou digite o seu.
6.  Selecione **Adicionar**. A caixa de diálogo é fechada e a amostra aparece na lista com o status "em execução".

Os campos exibidos dependem do desenho:

.. list-table::
    :header-rows: 1
    :widths: 22 48 30

    *   -   Campo
        -   O que faz
        -   Padrão e limites
    *   -   **Desenho amostral**
        -   Como os pontos são posicionados:

            -   ``random``: "Sorteio aleatório uniforme sobre os pixels válidos."
            -   ``stratified``: "Sorteios por classe com base nos valores do raster (estratos)."
            -   ``systematic``: "Grade regular — por total de pontos ou por espaçamento."
        -   ``random``.
    *   -   **Raster de área** (``random`` e ``systematic``) ou **Raster de estratos** (``stratified``)
        -   A camada raster da qual os pontos são sorteados. Os pixels dela que contêm dados são os *pixels válidos*; os pixels sem dados nunca são amostrados. Para uma amostra estratificada, cada valor distinto do raster é uma classe (estrato). O menu lista as camadas raster do projeto, com o ano.
        -   A primeira camada raster em ordem alfabética. Obrigatório.
    *   -   **Variável de máscara (opcional)**
        -   Um segundo raster que restringe os pixels válidos: "Somente os pixels em que esta máscara é diferente de zero são amostrados (p. ex. floresta no início)." Os pixels em que a máscara é 0 ou sem dados ficam de fora.
        -   Vazio (sem máscara). A máscara precisa estar na mesma grade que o raster acima, o que acontece com as camadas que compartilham a grade do projeto.
    *   -   **Alocação**
        -   Somente para ``stratified``. Como os pontos são distribuídos entre as classes (veja a próxima tabela).
        -   ``equal``.
    *   -   **Adaptar a alocação à taxa de desmatamento observada**
        -   Somente para ``stratified`` com a alocação ``deforisk``. Quando ativada, o número de pontos por classe é calculado a partir da área amostrada em vez de ser lido em **Número de amostras**: "Substitui a quantidade: 1000 pontos por Mha de área amostrada, limitado entre 10.000 e 50.000." A área amostrada é a área de todos os pixels válidos, em milhões de hectares (Mha).
        -   Desativada. **Número de amostras** continua no formulário e ainda precisa conter um número positivo, mas o valor não é usado.
    *   -   **Definir a grade por**
        -   Somente para ``systematic``. Define a grade por **Número de amostras** ou por **Distância entre os pontos (m)**.
        -   **Número de amostras**.
    *   -   **Número de amostras**
        -   O número de pontos a sortear: "Número total de pontos a sortear." Com a alocação ``deforisk``, é o número de pontos por classe. Não aparece para uma amostra sistemática definida por distância.
        -   10000. Um número inteiro maior que 0. Não há limite superior no formulário. Quando o número é igual ou superior ao número de pixels válidos, todo pixel válido vira um ponto.
    *   -   **Distância entre os pontos (m)**
        -   Somente para ``systematic`` definida por distância: "Espaçamento da grade em metros entre pontos vizinhos."
        -   1000. Maior que 0; um valor decimal é arredondado para um número inteiro de metros.
    *   -   **Nome da amostra**
        -   O nome com que a amostra é salva e listada, e o nome dos arquivos dela. A linha abaixo do campo o mostra: "Será salvo como 'random_1'."
        -   Sugerido a partir do desenho: ``random_1``, ``stratified_1``, ``systematic_1``… (o primeiro número livre). Ele acompanha o desenho até você digitar o seu. Obrigatório.
    *   -   **Semente aleatória** (em **Avançado**)
        -   O ponto de partida do sorteio aleatório: "A mesma semente e as mesmas entradas reproduzem os mesmos pontos." Selecione **Avançado** na parte inferior do formulário para exibi-la.
        -   1234. Um número inteiro. Com o campo vazio, cada execução sorteia pontos diferentes. Uma amostra sistemática não sorteia nada ao acaso e não usa a semente.

As três alocações de uma amostra estratificada:

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Alocação
        -   Como os pontos são distribuídos
    *   -   ``equal``
        -   "Total dividido igualmente entre as classes." Cada classe recebe o número de amostras dividido pelo número de classes, arredondado para baixo.
    *   -   ``proportional``
        -   "Total dividido proporcionalmente ao número de pixels de cada classe." Uma classe que cobre 90 % dos pixels válidos recebe 90 % dos pontos.
    *   -   ``deforisk``
        -   "Sorteia a quantidade solicitada de CADA classe (no estilo forestatrisk)." O total é o número de amostras multiplicado pelo número de classes: com 10000 amostras e uma camada de perda de duas classes (0 e 1), a amostra tem 20000 pontos. É a amostragem do plugin deforisk e do pacote forestatrisk (consulte `Método e contexto <risk-background_>`_).

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/sampling.gif
    :alt: Sobre a mesma camada de perda, uma amostra aleatória coloca poucos pontos em pixels desmatados, uma amostra estratificada com a alocação deforisk coloca tantos em pixels desmatados quanto em floresta estável, e uma grade sistemática mantém só os pontos que caem em pixels válidos

Em todas as alocações, uma classe com menos pixels válidos do que a sua cota entrega todos os seus pixels, e os pontos que faltam não são transferidos para as outras classes: o total pode ser menor que o número pedido.

.. tip::

    Para um modelo de risco de desmatamento, o desenho habitual é ``stratified`` com a alocação ``deforisk``, a camada de perda florestal do período de calibração como **Raster de estratos** e a cobertura florestal no início do período como máscara. A amostra passa a ter tantos pontos desmatados (classe 1) quantos pontos de floresta que permaneceu (classe 0). Para outro evento, use o alvo dele como **Raster de estratos** e uma camada da área onde ele pode acontecer como máscara.

.. attention::

    Escolha uma camada categórica como **Raster de estratos**. Quando uma camada contínua é escolhida, o formulário avisa que "A amostragem estratificada cria uma classe por valor de pixel distinto, então um raster contínuo produz centenas de estratos." O aviso não bloqueia **Adicionar**. Com a alocação ``deforisk``, o número de amostras é sorteado de cada uma dessas classes, de modo que a amostra pode ficar muito grande.

Como a grade sistemática é construída:

-   Por **Número de amostras**: o aplicativo toma um pixel a cada *k* linhas e a cada *k* colunas do raster, em que *k* é a raiz quadrada do número de pixels válidos dividido pelo número de amostras, arredondada para um número inteiro. O número de pontos obtido fica, portanto, próximo do número pedido, mas não igual a ele.
-   Por **Distância entre os pontos (m)**: a distância é convertida em um número inteiro de pixels, no mínimo um, ao longo das linhas e ao longo das colunas.

Nos dois casos, a grade começa na primeira linha e na primeira coluna do raster, e só são mantidos os pontos dela que caem em pixels válidos.

Quando o nome já é usado por uma amostra do projeto, a linha abaixo de **Nome da amostra** avisa "'random_1' já existe — criar vai substituí-lo." Selecionar **Adicionar** abre então a caixa de diálogo **Substituir o existente?**, com a mensagem "Já existe uma amostra chamada 'random_1'. Criar vai excluí-la e gerar uma nova." Selecione **Substituir** para excluir a amostra existente e os arquivos dela e gerar a nova, ou **Cancelar** para voltar ao formulário. O nome de uma amostra que ainda está sendo gerada não pode ser reutilizado.

O que a execução faz
""""""""""""""""""""

Depois que **Adicionar** é selecionado, o aplicativo trabalha em segundo plano, e as outras etapas continuam utilizáveis:

1.  Ele lê o raster (e a máscara) para encontrar os pixels válidos e, para uma amostra estratificada, as classes.
2.  Ele sorteia os pontos e os salva. O status muda para "tiles…" e a célula **Pontos** mostra as contagens.
3.  Ele constrói o arquivo usado para desenhar os pontos no mapa, salva a amostra no projeto e define o status como "pronto".

A execução também aparece entre as notificações do aplicativo, como "Gerando a amostra 'random_1'". Uma falha é informada ali e na lista.

Só uma amostra lê o seu raster por vez. Uma amostra iniciada enquanto outra está sendo sorteada espera a sua vez com o status "em execução".

A execução registra apenas a localização de cada ponto e o valor do raster amostrado sob ele. O alvo e as variáveis preditoras de um conjunto de dados são lidos nos pontos quando um modelo é treinado; os pontos que caem em um pixel sem dados de qualquer uma das camadas do conjunto de dados são deixados de fora do treinamento nesse momento.

Arquivos de saída
"""""""""""""""""

Cada amostra grava dois arquivos na pasta ``samples`` da pasta do projeto, com o nome da amostra::

    samples/
        stratified_1.gpkg
        stratified_1.pmtiles

-   O GeoPackage (``.gpkg``) contém um ponto por localização da amostra, no centro do respectivo pixel, no sistema de referência de coordenadas do raster amostrado. Ele tem três colunas: ``strata`` (o valor do raster amostrado no ponto), ``row`` e ``col`` (a posição do pixel no raster).
-   O arquivo ``.pmtiles`` é uma cópia dos pontos preparada para exibição no mapa. Quando ele não pode ser construído, a amostra ainda assim é salva e pode ser usada, e o mapa desenha os pontos a partir do GeoPackage.

.. _risk-sampling-map:

Mostrar uma amostra no mapa
^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: sampling-map | The map of the demo project zoomed on a deforestation front of Martinique with the sample sample_2001_2010 shown: red points on deforested pixels and green points on remaining forest, over the basemap; in the Sample designs list beside it the map icon of sample_2001_2010 is highlighted. Capture the map and the workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/sampling-map.png
    :alt: Uma amostra estratificada no mapa, com pontos vermelhos nos pixels desmatados e pontos verdes na floresta

Selecione **Mostrar no mapa** (o ícone de mapa com um sinal de mais) na linha de uma amostra concluída. O ícone vira uma ampulheta enquanto a camada é adicionada e depois **Remover do mapa** (o ícone de mapa com um sinal de menos), em destaque. Selecione-o de novo para retirar os pontos do mapa. Várias amostras podem ser exibidas juntas.

Os pontos são coloridos conforme o valor do raster amostrado sob eles:

.. list-table::
    :header-rows: 1
    :widths: 20 80

    *   -   Cor
        -   Pontos
    *   -   Vermelho
        -   Pontos cujo valor é 1: o evento, quando o raster amostrado é uma camada de perda florestal.
    *   -   Verde
        -   Pontos com qualquer outro valor.

Os pontos não têm entrada na legenda do mapa. As cores fazem sentido quando o raster amostrado é uma camada binária em que 1 é o evento. Para uma amostra aleatória ou sistemática sorteada de outro tipo de raster, elas apenas distinguem os pixels de valor 1 dos demais.

.. note::

    Uma amostra que ainda não tem arquivo de mapa (por exemplo, uma criada em uma versão anterior do aplicativo) o recebe na primeira vez em que é exibida, o que demora mais.

Ver os detalhes
^^^^^^^^^^^^^^^

Selecione **Detalhes** (o ícone de informação) na linha de uma amostra concluída para abrir uma cópia somente leitura do formulário com que a amostra foi criada: **Desenho amostral**, **Raster de área** ou **Raster de estratos**, **Variável de máscara (opcional)**, **Alocação** e **Adaptar a alocação à taxa de desmatamento observada** para uma amostra estratificada, **Número de amostras** ou **Distância entre os pontos (m)**, **Nome da amostra** e, em **Avançado**, a **Semente aleatória**. Uma opção que não foi definida mostra "—". O número de pontos obtido não é repetido aqui: leia-o na coluna **Pontos** da lista.

Selecione **Fechar** para sair da caixa de diálogo.

Uma amostra não pode ser editada. Para mudar um desenho, crie uma nova amostra, com o mesmo nome para substituir a primeira ou com outro nome para manter as duas.

Excluir uma amostra
^^^^^^^^^^^^^^^^^^^

1.  Selecione **Excluir** (o ícone de lixeira) na linha da amostra. A caixa de diálogo **Excluir amostra?** pergunta "Excluir a amostra 'random_1'? Isso a remove do projeto e exclui os seus arquivos. Esta ação não pode ser desfeita."
2.  Selecione **Excluir** para confirmar, ou **Cancelar** para manter a amostra.

A amostra é retirada do mapa e do projeto, e os dois arquivos dela são excluídos. Os modelos já treinados com ela continuam na lista de **Treinar**.

.. _risk-sampling-messages:

Mensagens comuns
^^^^^^^^^^^^^^^^

"Crie primeiro variáveis raster (etapa Harmonização)."
    O projeto não tem nenhuma camada raster harmonizada. Harmonize pelo menos uma variável raster em `Harmonização <risk-harmonization_>`_.

"Dê um nome à amostra."
    O campo **Nome da amostra** está vazio. Digite um nome.

"Uma amostra chamada '…' está sendo gerada — escolha outro nome."
    Uma amostra com esse nome ainda está "em execução" ou "tiles…". Digite outro nome, ou aguarde até que essa amostra esteja "pronto".

"Selecione uma variável raster válida." ou "Selecione uma variável de máscara válida."
    A camada escolhida não está mais no projeto. Escolha outra camada no campo.

"Informe um número positivo de amostras."
    **Número de amostras** está vazio, é 0 ou é negativo. Digite um número inteiro maior que 0. Isso também vale quando **Adaptar a alocação à taxa de desmatamento observada** está ativada.

"Informe uma distância positiva entre os pontos (m)."
    **Distância entre os pontos (m)** está vazio, é 0 ou é negativo. Digite uma distância maior que 0.

"'…' é uma variável contínua. A amostragem estratificada cria uma classe por valor de pixel distinto, então um raster contínuo produz centenas de estratos. Prefira uma variável categórica ou use amostragem aleatória/sistemática."
    O **Raster de estratos** é uma camada contínua. Escolha uma camada categórica, ou mude o **Desenho amostral** para ``random`` ou ``systematic``.

"Mask shape (…) != raster shape (…); raster and mask must be co-registered."
    Exibida abaixo de uma linha "falhou": a máscara não tem o mesmo número de linhas e colunas que o raster amostrado. Escolha uma máscara que esteja na mesma grade que o raster e depois crie a amostra de novo.

"Variable '…' not found or has no path."
    Exibida abaixo de uma linha "falhou": o raster ou a máscara foi removido do projeto, ou não tinha arquivo, quando a execução começou. Escolha uma camada listada como harmonizada e depois crie a amostra de novo.

"Não foi possível exibir a amostra no mapa: …"
    Não foi possível adicionar os pontos ao mapa nem removê-los dele; o final da mensagem informa o motivo. A amostra em si não é afetada. Selecione o ícone de mapa novamente.

"Erro desconhecido."
    Exibida abaixo de uma linha "falhou" quando a execução parou sem informar um motivo. Selecione **Dispensar** e depois crie a amostra de novo.

.. _risk-train:

Treinar
-------

A etapa **Treinar** ajusta os modelos de risco do projeto. Um *modelo* é uma família de modelos (por exemplo, uma floresta aleatória) ajustada a um `conjunto de dados <risk-dataset_>`_ e, para as famílias que aprendem com pontos, a uma `amostra <risk-sampling_>`_. Um projeto pode ter qualquer número de modelos: várias famílias no mesmo conjunto de dados para compará-las, ou a mesma família com parâmetros diferentes. Um modelo treinado não produz mapa por si só: os mapas são feitos na etapa `Inferência <risk-inference_>`_. **GLM (Regressão logística)**, **Random Forest** e **iCAR (modelo espacial bayesiano)** aprendem qualquer alvo binário. **Referência (JNR)** e **Janela móvel** são modelos de mudança florestal: precisam de uma camada de floresta, da distância dela até a borda da floresta e de um alvo com um ano inicial e um ano final no nome (consulte `Eventos diferentes do desmatamento <risk-background-events_>`_).

Abra a etapa **Treinar** do painel **Fluxo de trabalho**. Ela fica bloqueada até o projeto ter um conjunto de dados ("Crie primeiro um conjunto de dados"). A etapa mostra o botão **Novo modelo** e a lista **Modelos**.

.. shot: train-list | The Train step of the demo project martinique with its five trained models (jnr_v1, mw_v1, glm_v1, rf_v1, icar_v1), each with its "dataset · sample" line ("calibration · —" for jnr_v1 and mw_v1, "calibration · sample_2001_2010" for the others), its Type chip (JNR, MW, GLM, RF, iCAR), the green "ready" status and the Details and Delete icons. Crop to the Workflow panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/train-list.png
    :alt: A etapa Treinar com o botão Novo modelo e a lista de modelos treinados

A lista de modelos
^^^^^^^^^^^^^^^^^^

Cada linha de **Modelos** é um modelo treinado, ou um treinamento que está em execução ou que falhou. Uma lista vazia mostra "Nenhum modelo ainda — configure e treine um acima."

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Parte da linha
        -   Descrição
    *   -   **Nome**
        -   O nome com que o modelo é salvo: a chave da família, um sublinhado e o nome digitado no formulário (por exemplo ``glm_v1``). A linha abaixo dele traz o conjunto de dados e a amostra com que o modelo foi treinado, separados por "·"; uma família que não usa amostra mostra "—" no lugar. Uma linha em execução ou com falha mostra o nome como foi digitado (``v1``).
    *   -   **Tipo**
        -   A família do modelo, como uma etiqueta curta: **JNR**, **MW**, **GLM**, **RF** ou **iCAR**.
    *   -   **Status**
        -   "pronto" (ponto verde): o modelo está treinado e salvo no projeto. "em execução" (ampulheta): o treinamento está em andamento. "falhou" (ponto vermelho): o treinamento parou por um erro; o erro é mostrado em vermelho abaixo da linha, e **detalhes** abre o texto completo.
    *   -   **Detalhes** (ícone de informação)
        -   Abre os detalhes do modelo: a configuração e as estatísticas de treinamento dele (consulte `Detalhes e estatísticas do modelo <risk-train-details_>`_). Somente em uma linha "pronto".
    *   -   **Excluir** (ícone de lixeira)
        -   Exclui o modelo (consulte `Excluir um modelo <risk-train-delete_>`_). Somente em uma linha "pronto".
    *   -   **Dispensar** (ícone de X)
        -   Remove uma linha "falhou" da lista. Não altera nada no projeto.

Uma linha "em execução" não tem ação: um treinamento não pode ser interrompido depois de iniciado. As linhas "em execução" e "falhou" pertencem à sessão atual: elas somem quando o aplicativo é reiniciado, enquanto os modelos treinados permanecem no projeto.

.. _risk-train-new:

Treinar um modelo
^^^^^^^^^^^^^^^^^

.. shot: train-form-glm | The "New model" dialog with Model = GLM (Logistic Regression), Dataset = calibration (target loss_forest_tmf_2001_2010), Sample = sample_2001_2010, Model name = v1 with the line "Will be saved as 'glm_v1'." and the Advanced parameters panel open, showing the Model formula without C(forest_tmf), Solver = lbfgs, Max iterations = 1000 and Random seed = 1234. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/train-form-glm.png
    :alt: A caixa de diálogo Novo modelo preenchida para um GLM, com os parâmetros avançados abertos

1.  Selecione **Novo modelo**. A caixa de diálogo **Novo modelo** é aberta.
2.  Escolha a família em **Modelo**. O ícone de informação dentro do campo abre uma breve descrição da família selecionada: a abordagem, os dados de treinamento de que precisa e o que ela produz.
3.  Escolha o **Conjunto de dados**. Ele fornece o alvo e as camadas preditoras com que o modelo é treinado.
4.  Para **GLM (Regressão logística)**, **Random Forest** e **iCAR (modelo espacial bayesiano)**, escolha a **Amostra**: os pontos em que os dados de treinamento são lidos nas camadas do conjunto de dados.
5.  Para **Referência (JNR)** e **Janela móvel**, preencha os campos em **Variáveis**: cada um indica a camada do conjunto de dados que cumpre um determinado papel (consulte `Os modelos <risk-models_>`_).
6.  Confira o **Nome do modelo**. O aplicativo sugere ``v1``, depois ``v2`` e assim por diante para cada família.
7.  Opcionalmente, abra **Parâmetros avançados** para alterar a fórmula ou os parâmetros da família. Todo parâmetro tem um valor padrão, portanto esta etapa pode ser pulada.
8.  Selecione **Adicionar**. O aplicativo verifica o formulário. Se faltar algo, o motivo é mostrado em vermelho na parte inferior da caixa de diálogo, que permanece aberta para correções. Caso contrário, a caixa de diálogo é fechada e o treinamento começa (consulte `Como o treinamento é executado <risk-train-run_>`_).

**Cancelar** fecha a caixa de diálogo sem treinar. A caixa de diálogo mantém a família, o conjunto de dados e os valores dos parâmetros para o próximo modelo da sessão; o nome e a fórmula são redefinidos.

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Campo
        -   Descrição, padrão e limites
    *   -   **Modelo**
        -   A família do modelo: **Referência (JNR)**, **Janela móvel**, **GLM (Regressão logística)**, **Random Forest** ou **iCAR (modelo espacial bayesiano)**. Começa em **Referência (JNR)**.
    *   -   **Conjunto de dados**
        -   Um dos conjuntos de dados do projeto, listados em ordem alfabética. Começa no primeiro. Para **Referência (JNR)** e **Janela móvel**, o nome do alvo do conjunto de dados precisa conter um ano inicial e um ano final (por exemplo ``loss_forest_tmf_2001_2010``): a duração do período é lida a partir deles.
    *   -   **Amostra**
        -   Uma das amostras do projeto. Somente para as três famílias que aprendem com pontos. Quando o projeto não tem nenhuma, a lista mostra "Nenhuma amostra. Gere uma na etapa Amostragem."
    *   -   **Variáveis**
        -   Somente para **Referência (JNR)** e **Janela móvel**: um menu suspenso por camada de que a família precisa. Cada um lista as variáveis preditoras do conjunto de dados selecionado e o alvo dele. Todos os campos são obrigatórios e começam vazios.
    *   -   **Nome do modelo**
        -   Obrigatório. Letras, dígitos, "-" e "_" são mantidos; qualquer outro caractere vira um sublinhado. A linha abaixo do campo mostra o nome com que o modelo é salvo, por exemplo "Será salvo como 'glm_v1'.", ou informa que já existe um modelo com esse nome: "'glm_v1' já existe — criar vai substituí-lo."
    *   -   **Parâmetros avançados**
        -   Um painel, fechado por padrão, com a **Fórmula do modelo** (para as três famílias que aprendem com pontos) e os parâmetros da família. Um parâmetro numérico deixado vazio faz o treinamento falhar, exceto **Semente aleatória**.

.. _risk-train-formula:

A fórmula do modelo
"""""""""""""""""""

**GLM (Regressão logística)**, **Random Forest** e **iCAR (modelo espacial bayesiano)** descrevem o que aprendem com uma *fórmula*, escrita na sintaxe da biblioteca Patsy. O aplicativo a escreve a partir do conjunto de dados selecionado ("Gerando a fórmula a partir do conjunto de dados selecionado…"), nesta forma::

    I(loss_forest_tmf_2001_2010) + trial ~ scale(altitude) + scale(roads_dist) + C(protected_area)

-   O lado esquerdo contém o alvo do conjunto de dados e ``trial``, uma coluna que o aplicativo adiciona à tabela de treinamento.
-   O lado direito contém um termo por variável preditora do conjunto de dados. Uma camada contínua é envolvida em ``scale()``, que a centraliza e a padroniza. Uma camada categórica é envolvida em ``C()``, que dá a cada categoria o seu próprio termo.

A fórmula pode ser editada, por exemplo para remover uma variável preditora ou para adicionar uma interação. O aplicativo a verifica quando **Adicionar** é selecionado:

-   ela tem exatamente um ``~``, com termos dos dois lados;
-   o lado esquerdo contém o alvo do conjunto de dados, e nada além do alvo e de ``trial``;
-   o lado direito usa apenas variáveis preditoras do conjunto de dados selecionado, e não usa o alvo, ``trial`` nem ``cell`` (o iCAR adiciona ``cell`` por conta própria).

.. note::

    Uma fórmula editada é descartada quando outro conjunto de dados é escolhido e quando a caixa de diálogo é fechada. Remover uma variável preditora da fórmula não torna a predição mais leve: todas as camadas preditoras do conjunto de dados continuam sendo lidas no momento da predição.

As categorias de uma camada categórica são armazenadas quando a camada é harmonizada, e o aplicativo as adiciona aos termos ``C()`` quando o treinamento começa. Assim, uma predição pode encontrar uma categoria que nenhum ponto de amostra contém.

.. _risk-train-run:

Como o treinamento é executado
""""""""""""""""""""""""""""""

O treinamento é executado em segundo plano: a caixa de diálogo é fechada, uma linha "em execução" aparece em **Modelos** e uma notificação de tarefa intitulada "Treinando o modelo 'v1'" acompanha o trabalho. Não há porcentagem: a linha continua "em execução" até o treinamento terminar. O restante do aplicativo pode ser usado enquanto isso.

Vários treinamentos podem ser executados ao mesmo tempo: cada **Adicionar** inicia imediatamente o seu próprio treinamento, sem fila. Um treinamento não pode ser cancelado.

Quando o treinamento termina, o modelo é salvo no projeto e a linha dele passa a "pronto"; ele fica então disponível na etapa `Inferência <risk-inference_>`_. Se o treinamento falha, a linha passa a "falhou" com o erro abaixo dela, e nada é adicionado ao projeto.

O tempo necessário depende da família. **Referência (JNR)** e **Janela móvel** leem rasters inteiros. **GLM (Regressão logística)** e **Random Forest** primeiro leem as camadas do conjunto de dados em cada ponto de amostra e depois se ajustam em pouco tempo. **iCAR (modelo espacial bayesiano)** é o mais lento (consulte `iCAR <risk-train-icar_>`_).

.. _risk-models:

Os modelos
^^^^^^^^^^

O aplicativo oferece cinco famílias, nesta ordem no menu suspenso **Modelo**. As duas primeiras vêm do método de mapeamento de risco Jurisdictional and Nested REDD+ (JNR) e não precisam de amostra; as outras três são modelos estatísticos ajustados com uma amostra. Consulte `Método e contexto <risk-background_>`_ para o método e `Referências <risk-references_>`_ para as fontes.

.. list-table::
    :header-rows: 1
    :widths: 24 16 16 16 28

    *   -   Família
        -   Amostra
        -   **Variáveis**
        -   **Fórmula do modelo**
        -   Estatísticas exibidas
    *   -   **Referência (JNR)**
        -   Não
        -   Quatro camadas
        -   Não
        -   Limiar de distância, curva de distância
    *   -   **Janela móvel**
        -   Não
        -   Três camadas
        -   Não
        -   Limiar de distância, curva de distância
    *   -   **GLM (Regressão logística)**
        -   Sim
        -   Não
        -   Sim
        -   Coeficientes, razões de chances
    *   -   **Random Forest**
        -   Sim
        -   Não
        -   Sim
        -   Importância das variáveis
    *   -   **iCAR (modelo espacial bayesiano)**
        -   Sim
        -   Não
        -   Sim
        -   Coeficientes com intervalos, efeito espacial, diagnósticos da amostragem

O aplicativo não verifica o intervalo de valores de um parâmetro. Um valor que o método não consegue usar faz o treinamento falhar, com o erro abaixo da linha.

.. _risk-train-jnr:

Referência (JNR)
""""""""""""""""

.. shot: train-form-jnr | The "New model" dialog with Model = Benchmark (JNR), Dataset = calibration, the four Variables fields filled in (Forest-loss variable = loss_forest_tmf_2001_2010, Forest-edge variable = forest_tmf_edge, Forest variable = forest_tmf, Subjurisdiction variable = subj), each with its hint, and Model name = v1. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/train-form-jnr.png
    :alt: A caixa de diálogo Novo modelo para o modelo de referência JNR, com os seus quatro campos de variáveis

O modelo de referência pressupõe que o risco de desmatamento depende apenas da distância até a borda da floresta e da subjurisdição. Ele segue o modelo de referência do método de mapeamento de risco JNR, com a biblioteca ``riskmapjnr``. Não usa camadas preditoras nem amostra, e é a linha de base com a qual os outros modelos são comparados.

O treinamento encontra o *limiar de distância*: a distância até a borda da floresta dentro da qual ocorreu a parcela escolhida do desmatamento do período (99,5 % por padrão). A floresta entre a borda e o limiar é então dividida em classes de distância que se alargam com a distância. O mapa das classes por subjurisdição e a taxa de desmatamento de cada classe são calculados na etapa `Inferência <risk-inference_>`_.

**Variáveis** (todas obrigatórias):

.. list-table::
    :header-rows: 1
    :widths: 28 72

    *   -   Campo
        -   Camada a escolher
    *   -   **Variável de perda florestal**
        -   A camada de perda florestal do período: 1 onde a floresta foi perdida, 0 no restante. Em geral, o alvo do conjunto de dados. A camada deve conter apenas 0 e 1, e pelo menos um pixel com 1.
    *   -   **Variável de borda da floresta**
        -   A distância até a borda da floresta, em metros, no início do período (consulte `Camadas derivadas <risk-derived_>`_).
    *   -   **Variável de floresta**
        -   A máscara de floresta no início do período (1 = floresta).
    *   -   **Variável de subjurisdição**
        -   A camada de zonas de subjurisdição para as quais as taxas são calculadas.

**Parâmetros avançados**:

.. list-table::
    :header-rows: 1
    :widths: 28 14 58

    *   -   Parâmetro
        -   Padrão
        -   O que faz
    *   -   **Linhas por bloco**
        -   128
        -   O número de linhas do raster lidas por vez. Um valor maior usa mais memória e menos leituras. Não altera o resultado.
    *   -   **Limiar de desmatamento (%)**
        -   99.5
        -   A parcela acumulada do desmatamento que define o limiar de distância. O aplicativo procura o limiar até 5000 m da borda da floresta, em passos de 30 m: quando a parcela não é atingida dentro dessa distância, o treinamento falha (consulte `Mensagens comuns <risk-train-messages_>`_). Use um valor abaixo de 100.

.. _risk-train-mw:

Janela móvel
""""""""""""

O modelo de janela móvel atribui a cada pixel de floresta a taxa de desmatamento observada ao redor dele: a parcela da floresta de uma janela quadrada, centrada no pixel, que foi perdida durante o período, convertida em uma taxa anual. É uma regra espacial, sem aprendizado de máquina e sem amostra, calculada com o método da biblioteca ``riskmapjnr``. Um modelo contém vários tamanhos de janela, e cada tamanho gera o seu próprio mapa de risco: uma janela pequena preserva o detalhe local, uma grande mostra uma tendência mais ampla.

O treinamento encontra o mesmo limiar de distância do modelo de referência e depois grava um raster de taxa local por tamanho de janela. A duração do período é lida a partir dos anos no nome do alvo.

**Variáveis** (todas obrigatórias): **Variável de perda florestal**, **Variável de borda da floresta** e **Variável de floresta**, como em `Referência (JNR) <risk-train-jnr_>`_. As camadas de perda florestal e de floresta precisam estar na mesma grade, o que acontece com as camadas harmonizadas.

**Parâmetros avançados**:

.. list-table::
    :header-rows: 1
    :widths: 28 14 58

    *   -   Parâmetro
        -   Padrão
        -   O que faz
    *   -   **Tamanhos de janela (px, separados por vírgula)**
        -   5, 11, 21
        -   Os lados das janelas, em pixels, separados por vírgulas. Cada tamanho deve ser um número inteiro e ímpar, não maior que **Linhas por bloco**.
    *   -   **Linhas por bloco**
        -   256
        -   O número de linhas do raster lidas por vez. Um valor maior usa mais memória e menos leituras.
    *   -   **Limiar de desmatamento (%)**
        -   99.5
        -   Como no modelo de referência: a parcela acumulada do desmatamento que define o limiar de distância, procurado até 5000 m da borda da floresta.

.. _risk-train-glm:

GLM (Regressão logística)
"""""""""""""""""""""""""

O modelo linear generalizado (GLM) é uma regressão logística: ele estima a probabilidade de desmatamento a partir de uma soma ponderada das variáveis preditoras. É rápido de treinar e fácil de interpretar, pois cada variável preditora recebe um coeficiente que indica em que direção, e com que intensidade, ela desloca o risco. O aplicativo o ajusta com o ``LogisticRegression`` da biblioteca scikit-learn, com as configurações padrão dessa biblioteca, exceto os três parâmetros abaixo.

Dados de treinamento: uma amostra, e o alvo e as variáveis preditoras do conjunto de dados lidos nos pontos da amostra. Os pontos com valor ausente em uma das camadas são deixados de fora. Saída: um mapa de probabilidade de desmatamento na etapa `Inferência <risk-inference_>`_, e os coeficientes nas estatísticas do modelo.

.. list-table::
    :header-rows: 1
    :widths: 28 14 58

    *   -   Parâmetro
        -   Padrão
        -   O que faz
    *   -   **Fórmula do modelo**
        -   A partir do conjunto de dados
        -   Consulte `A fórmula do modelo <risk-train-formula_>`_.
    *   -   **Solucionador**
        -   lbfgs
        -   O algoritmo que ajusta os coeficientes: lbfgs, liblinear, newton-cg, sag ou saga. O lbfgs serve para a maioria dos casos.
    *   -   **Máximo de iterações**
        -   1000
        -   O número máximo de iterações do solucionador. Aumente-o quando as estatísticas mostrarem que o solucionador usou todas elas (consulte `Estatísticas do GLM <risk-train-stats-glm_>`_).
    *   -   **Semente aleatória**
        -   1234
        -   Torna o ajuste reproduzível.

.. _risk-train-rf:

Random Forest
"""""""""""""

Uma floresta aleatória é um conjunto de árvores de decisão, cada uma cultivada com uma parte aleatória dos pontos de treinamento e das variáveis preditoras. Cada árvore vota se um pixel está em risco, e a média dos votos dá uma probabilidade. O modelo capta efeitos não lineares e interações entre variáveis preditoras sem que seja preciso escrevê-los na fórmula. O aplicativo o ajusta com o ``RandomForestClassifier`` da biblioteca scikit-learn.

Os dados de treinamento e a saída são os do GLM, com pontuações de importância das variáveis preditoras em vez de coeficientes.

.. list-table::
    :header-rows: 1
    :widths: 28 14 58

    *   -   Parâmetro
        -   Padrão
        -   O que faz
    *   -   **Fórmula do modelo**
        -   A partir do conjunto de dados
        -   Consulte `A fórmula do modelo <risk-train-formula_>`_.
    *   -   **Número de árvores**
        -   100
        -   O número de árvores. Mais árvores dão um modelo mais estável e um treinamento mais lento; de 100 a 500 é o usual.
    *   -   **Profundidade máxima**
        -   15
        -   A profundidade máxima que uma árvore pode atingir. Um valor menor protege contra o sobreajuste.
    *   -   **Mínimo de amostras por folha**
        -   2
        -   O número mínimo de pontos de treinamento que uma folha pode conter. Um valor maior suaviza as predições.
    *   -   **Semente aleatória**
        -   1234
        -   Torna as árvores reproduzíveis.

.. _risk-train-icar:

iCAR (modelo espacial bayesiano)
""""""""""""""""""""""""""""""""

O modelo condicional autorregressivo intrínseco (iCAR) é uma regressão logística com um termo a mais: um *efeito aleatório espacial*, chamado rho, estimado para cada célula de uma grade grosseira sobreposta à área. O rho capta o que as variáveis preditoras não explicam e que as células vizinhas têm em comum, por exemplo uma região em que o desmatamento é maior do que as suas estradas e declividades sugerem. O modelo é bayesiano: ele é ajustado por amostragem de Monte Carlo via cadeias de Markov (MCMC) com a biblioteca ``forestatrisk``. É a família mais lenta de treinar.

Dados de treinamento: como no GLM. Saída: um mapa de probabilidade de desmatamento na etapa `Inferência <risk-inference_>`_, os coeficientes com os seus intervalos de credibilidade e um raster de rho interpolado para uma grade fina.

.. list-table::
    :header-rows: 1
    :widths: 28 14 58

    *   -   Parâmetro
        -   Padrão
        -   O que faz
    *   -   **Fórmula do modelo**
        -   A partir do conjunto de dados
        -   Consulte `A fórmula do modelo <risk-train-formula_>`_. O termo espacial ``cell`` é adicionado pelo aplicativo.
    *   -   **Tamanho da célula (km)**
        -   10
        -   O lado das células quadradas da grade espacial. Cada célula recebe o seu próprio rho, ligado aos das vizinhas.
    *   -   **Iterações MCMC**
        -   4000
        -   As iterações de amostragem mantidas depois do aquecimento. Mais iterações melhoram as estimativas e levam mais tempo.
    *   -   **Iterações de aquecimento**
        -   4000
        -   As primeiras iterações, descartadas para que a amostragem se estabilize antes de ser registrada. O tempo de treinamento cresce com a soma das duas.
    *   -   **Fator de afinamento**
        -   1
        -   Mantém uma iteração a cada tantas. 1 mantém todas.
    *   -   **Variância a priori (rho)**
        -   -1
        -   A variância a priori do efeito espacial. -1 usa uma priori uniforme.
    *   -   **Valor inicial de beta**
        -   -99
        -   O valor inicial dos coeficientes. -99 os inicia a partir das estimativas de uma regressão logística; qualquer outro valor inicia todos eles nesse valor.
    *   -   **Semente aleatória**
        -   1234
        -   Torna a amostragem reproduzível.
    *   -   **Tamanho da célula de interpolação**
        -   0.1
        -   O tamanho da célula, em quilômetros, para o qual o rho ajustado é interpolado no seu raster de saída.

.. shot: train-form-icar-warning | The "New model" dialog with Model = iCAR (Bayesian Spatial), Dataset = calibration and Sample = sample_2001_2010, showing the orange warning "Training this iCAR model could take about 12 min, mostly because of subj (34 categories; about 11× faster without it). …" between the Sample field and the Model name. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/train-form-icar-warning.png
    :alt: A caixa de diálogo Novo modelo para o iCAR com o aviso de treinamento demorado

.. attention::

    Cada categoria de uma camada categórica adiciona um coeficiente, e o tempo de treinamento do iCAR cresce com o quadrado do número de coeficientes. Quando o aplicativo estima que o treinamento levaria mais de dez minutos, e que deixar de fora uma camada categórica o reduziria pelo menos à metade, a caixa de diálogo mostra um aviso como "Treinar este modelo iCAR pode levar cerca de 3 h, principalmente por causa de subj (106 categorias; cerca de 40× mais rápido sem ela). …". O treinamento não é bloqueado. Para encurtá-lo, duplique o conjunto de dados na etapa `Conjunto de dados <risk-dataset_>`_ e retire essa camada, ou apague o termo ``C()`` dela da fórmula em **Parâmetros avançados**. A estimativa usa o número de pontos de amostra, a fórmula e as duas contagens de iterações; ela é aproximada.

.. _risk-train-details:

Detalhes e estatísticas do modelo
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Selecione o ícone de informação (**Detalhes**) de uma linha "pronto". A caixa de diálogo, cujo título é o nome do modelo, tem duas abas. **Fechar** a fecha.

.. shot: train-details-config | The details dialog of glm_v1 on the Configuration tab: Model, Dataset, Sample and Model name shown as read-only fields, and the Advanced parameters panel open with the Model formula, Solver, Max iterations and Random seed. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/train-details-config.png
    :alt: A aba Configuração dos detalhes de um modelo

**Configuração** mostra, somente para leitura, com o que o modelo foi treinado, na disposição do formulário **Novo modelo**: **Modelo**, **Conjunto de dados**, **Amostra**, as **Variáveis**, **Nome do modelo** e, em **Parâmetros avançados**, a fórmula e os parâmetros. Nada pode ser editado: para mudar uma configuração, treine outro modelo.

**Estatísticas** mostra o que o treinamento mediu. Começa com uma fileira de cartões, seguida de uma tabela ou de um gráfico que depende da família.

.. attention::

    Todas as estatísticas descrevem o ajuste aos dados de treinamento, como lembra a nota na parte inferior da aba: "* Ajuste de treinamento — medido nas mesmas amostras com as quais o modelo foi ajustado. Para a acurácia do mapa, execute uma avaliação." Elas não dizem qual é a acurácia do mapa: esse é o objetivo da etapa `Avaliação <risk-evaluation_>`_.

Os cartões:

.. list-table::
    :header-rows: 1
    :widths: 28 18 54

    *   -   Cartão
        -   Famílias
        -   Significado
    *   -   **Amostras**
        -   GLM, RF, iCAR
        -   O número de pontos de amostra usados, depois de retirados os pontos com valor ausente.
    *   -   **Eventos**
        -   GLM, RF, iCAR
        -   O número desses pontos em que o alvo é 1 (a floresta foi perdida), seguido, entre parênteses, do desenho amostral: a estratégia, a alocação quando há uma, e o nome dele. Em uma amostra balanceada, essa proporção é definida pelo desenho: não é a proporção de desmatamento na paisagem.
    *   -   **Deviance**
        -   GLM, RF, iCAR
        -   O quanto as probabilidades ajustadas se afastam dos 0 e 1 observados nos pontos de treinamento (duas vezes a soma da log-loss): quanto menor, mais próximo o ajuste. Compare-a apenas entre modelos treinados com o mesmo conjunto de dados e a mesma amostra. Para o iCAR, o intervalo de credibilidade de 95 % vem em seguida, entre parênteses.
    *   -   **Deviância explicada vs. nula**
        -   iCAR
        -   A parcela da deviance de um modelo sem nenhuma variável preditora (que prevê a mesma probabilidade em toda parte) que o modelo elimina.
    *   -   **Limiar de distância (m)**
        -   JNR, MW
        -   A distância até a borda da floresta encontrada pelo treinamento.
    *   -   **Desmatamento dentro do limiar (%)**
        -   JNR, MW
        -   A parcela do desmatamento do período que fica dentro dessa distância. É o primeiro valor acima do parâmetro **Limiar de desmatamento (%)**.
    *   -   **Total desmatado (ha)**
        -   JNR, MW
        -   A área de floresta perdida durante o período, segundo a camada de perda florestal.
    *   -   **Classes de vulnerabilidade**
        -   JNR
        -   O número de classes de distância entre a borda da floresta e o limiar.
    *   -   **Vrho**
        -   iCAR
        -   A variância do efeito espacial, com o seu intervalo de credibilidade de 95 % entre parênteses. Quanto maior ela for, mais o rho pode diferir de uma célula para a seguinte.
    *   -   **Rho mínimo (por célula)**, **Rho máximo (por célula)**, **Rho DP (por célula)**
        -   iCAR
        -   O menor valor, o maior valor e o desvio padrão do rho nas células da grade espacial (não no raster interpolado). Uma dispersão próxima de zero significa que o efeito espacial acrescenta pouco às variáveis preditoras.
    *   -   **Treinado em**
        -   Todas
        -   A data e a hora em que o treinamento terminou.

Um cartão só é exibido quando o valor dele existe. Os números são escritos com vírgula entre os milhares (por exemplo "12,345").

.. _risk-train-stats-glm:

Estatísticas do GLM
"""""""""""""""""""

.. shot: train-stats-glm | The details dialog of glm_v1 on the Statistics tab: the Samples, Events, Deviance and Trained at cards, the Coefficients table (Predictor, Estimate, Odds ratio, Effect with red and green bars), the "Show categorical levels separately" switch with its information icon, the two Intercept lines, the "Solver iterations" line and the training-fit note. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/train-stats-glm.png
    :alt: A aba Estatísticas de um GLM com a tabela de coeficientes

A tabela **Coeficientes** tem uma linha por termo da fórmula:

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Coluna
        -   Como ler
    *   -   **Preditor**
        -   O termo, como está escrito na fórmula (por exemplo ``scale(altitude)``).
    *   -   **Estimativa**
        -   O coeficiente, na escala de log-odds. Positivo: o risco aumenta com a variável preditora. Negativo: o risco diminui. Como as variáveis preditoras contínuas são padronizadas por ``scale()``, uma estimativa é o efeito de um desvio padrão da variável, e as estimativas podem ser comparadas entre si.
    *   -   **Razão de chances**
        -   A exponencial da estimativa: por quanto as chances de desmatamento são multiplicadas. Acima de 1, a variável preditora aumenta o risco; abaixo de 1, ela o reduz.
    *   -   **Efeito**
        -   Uma barra desenhada a partir de uma linha central: para a direita, em vermelho, para uma estimativa positiva; para a esquerda, em verde, para uma negativa. O comprimento dela é relativo à maior estimativa da tabela, de modo que as barras comparam os termos de um mesmo modelo, não dois modelos.

Uma camada categórica tem um coeficiente por categoria, cada um comparado com uma categoria de *referência*. A tabela mostra primeiro uma camada assim como uma única linha, com o nome da categoria que ela representa (por exemplo ``subj (= 9)``): o contraste mais forte dela. **Mostrar os níveis categóricos separadamente** lista cada categoria na sua própria linha (``subj = 9``). O ícone de informação ao lado da chave (**Como ler os coeficientes**) explica a regra e indica a categoria de referência de cada camada.

Abaixo da tabela:

-   "Intercepto (termo do delineamento): …" e "Intercepto (ajustado): …" são dois números distintos: o termo constante da fórmula e o intercepto ajustado pelo solucionador.
-   "Iterações do solucionador: 85 / 1000 (abaixo do limite sugere convergência — é uma heurística, não uma garantia)" dá as iterações usadas em relação a **Máximo de iterações**. Quando os dois números são iguais, o solucionador foi interrompido pelo limite: treine de novo com mais iterações.

O GLM não fornece intervalos: o tamanho de uma estimativa, por si só, não diz se o efeito é certo.

.. _risk-train-stats-rf:

Estatísticas do Random Forest
"""""""""""""""""""""""""""""

.. shot: train-stats-rf | The details dialog of rf_v1 on the Statistics tab: the Samples, Events, Deviance and Trained at cards, the "Variable importance" header with its "exploratory" chip, the horizontal bar chart with the features sorted from the most to the least important, and the "OOB accuracy (training sample)" line. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/train-stats-rf.png
    :alt: A aba Estatísticas de uma floresta aleatória com o gráfico de importância das variáveis

**Importância das variáveis** é um gráfico de barras com as variáveis preditoras ordenadas da mais para a menos importante, limitado às 15 primeiras. Uma barra mede o quanto as árvores se apoiaram na variável para separar a floresta perdida da floresta mantida; as barras de todos os termos somam 1. Aponte para uma barra para ler o valor dela.

A etiqueta **exploratório** é um lembrete para ler o gráfico com cuidado. Esse tipo de importância favorece as camadas contínuas e as camadas com muitas categorias, e não diz se uma variável preditora aumenta ou reduz o risco, nem que ela causa desmatamento.

Uma camada categórica é mostrada como uma única barra, a soma das suas categorias. **Mostrar os níveis categóricos separadamente** dá a cada categoria a sua própria barra.

"Acurácia OOB (amostra de treinamento): …" é a acurácia out-of-bag (OOB): cada árvore é testada nos pontos de treinamento que ela não viu. Ela é medida na amostra de treinamento e não substitui uma avaliação.

.. _risk-train-stats-icar:

Estatísticas do iCAR
""""""""""""""""""""

.. shot: train-stats-icar | The details dialog of icar_v1 on the Statistics tab: the Samples, Events, Deviance (with interval), Deviance explained vs. null, Vrho, Rho min, Rho max, Rho SD and Trained at cards, the Coefficients table (Predictor, Estimate, SD, CI 2.5%, CI 97.5%, Effect), the note "Posterior mean with 95% credible interval. Intervals crossing zero are muted." and the MCMC diagnostics panel open with its two lines. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/train-stats-icar.png
    :alt: A aba Estatísticas de um modelo iCAR com coeficientes, intervalos de credibilidade e diagnósticos da amostragem

A tabela **Coeficientes** se lê como a do GLM, com a incerteza de cada coeficiente:

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Coluna
        -   Como ler
    *   -   **Preditor**
        -   O termo da fórmula.
    *   -   **Estimativa**
        -   A média dos valores amostrados do coeficiente, na escala de log-odds.
    *   -   **DP**
        -   O desvio padrão deles.
    *   -   **IC 2.5%** e **IC 97.5%**
        -   Os dois extremos do intervalo de credibilidade de 95 %. Quando os dois têm o mesmo sinal, a direção do efeito é sustentada pelos dados. Quando o intervalo cruza o zero, não é.
    *   -   **Efeito**
        -   A mesma barra do GLM. Ela fica cinza quando o intervalo cruza o zero.

As camadas categóricas são mostradas como no GLM. A linha única representa então a maior estimativa entre as categorias cujo intervalo não cruza o zero, ou a maior de todas quando nenhuma se qualifica.

O efeito espacial não está na tabela: leia-o nos cartões **Vrho** e de rho.

**Diagnósticos MCMC** é um painel abaixo da tabela. Ele indica se a amostragem é confiável, com dois números explicados pelo seu ícone de informação (**Sobre os diagnósticos MCMC**):

-   O *R-hat* compara a primeira e a segunda metade da amostragem registrada. Fica próximo de 1 quando a amostragem foi estável; acima de 1,1, as duas metades diferem claramente.
-   A *amostra efetiva* é o número de valores independentes a que as iterações registradas equivalem. Abaixo de 100, os extremos dos intervalos são imprecisos.

O painel tem até duas linhas:

-   "Mistura dos coeficientes — pior R-hat …, menor amostra efetiva …." dá o pior caso entre todos os coeficientes. Quando ele ultrapassa um dos dois limites, o painel fica aberto com um ícone de alerta laranja e acrescenta "As cadeias dos coeficientes podem não ter convergido; interprete as estimativas acima com cautela. Considere mais iterações MCMC.": treine de novo com mais **Iterações MCMC**.
-   "Efeito espacial (Vrho) — R-hat …, amostra efetiva …." dá o mesmo para o Vrho. O Vrho costuma misturar-se lentamente; a linha mostra então "O efeito espacial (Vrho) misturou-se lentamente (…); seu intervalo é menos confiável do que o mostrado. Mais iterações o refinariam." Isso, por si só, não põe os coeficientes em dúvida.

O aplicativo guarda esses números, não os valores amostrados em si: não há gráficos de traço.

.. _risk-train-stats-rmj:

Estatísticas dos modelos de referência e de janela móvel
""""""""""""""""""""""""""""""""""""""""""""""""""""""""

.. shot: train-stats-jnr | The details dialog of jnr_v1 on the Statistics tab: the Distance threshold (m) (330), Deforestation within (%) (99.54), Total deforested (ha), Vulnerability classes and Trained at cards, and the chart "Cumulative deforestation by distance to forest edge" with its dashed vertical line labelled with the threshold in metres. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/train-stats-jnr.png
    :alt: A aba Estatísticas de um modelo de referência JNR com a curva de desmatamento acumulado

**Desmatamento acumulado por distância até a borda da floresta** é uma curva: o eixo horizontal é a distância até a borda da floresta em metros, o eixo vertical é a parcela do desmatamento do período encontrada dentro dessa distância. A linha vertical tracejada, rotulada com o seu valor em metros, é o limiar de distância. Uma curva que sobe rápido significa que o desmatamento fica perto da borda da floresta.

A curva é lida da tabela de distâncias que o treinamento gravou (``tab_dist.csv``). A mesma curva é salva como imagem ao lado dela.

Treinar um modelo novamente
^^^^^^^^^^^^^^^^^^^^^^^^^^^

Um modelo não pode ser editado nem executado de novo a partir da linha dele. Para treinar com outras configurações, selecione **Novo modelo** e dê um novo nome ao modelo: o modelo anterior continua na lista, para que os dois possam ser comparados.

Selecionar **Adicionar** com o nome de um modelo existente abre a confirmação **Substituir o existente?** ("Já existe um modelo chamado 'glm_v1'. O treinamento vai substituí-lo e excluir os seus arquivos. Esta ação não pode ser desfeita."). **Substituir** inicia o treinamento; o modelo anterior é removido quando o novo treinamento é bem-sucedido, e mantido quando ele falha.

.. attention::

    Substituir exclui os arquivos do modelo anterior ao final do novo treinamento. A tabela de treinamento de um modelo GLM, de floresta aleatória ou iCAR, e os rasters e a tabela de distâncias de um modelo de janela móvel ou JNR treinado com o mesmo conjunto de dados, recebem o nome do modelo e do conjunto de dados, não da data: o novo treinamento os grava com os mesmos nomes, e eles são excluídos junto com o modelo anterior. Para reutilizar um nome, exclua antes o modelo anterior (consulte `Excluir um modelo <risk-train-delete_>`_) e depois treine o novo.

O nome de um modelo cujo treinamento ainda está em execução não pode ser usado de novo até que ele termine.

.. _risk-train-delete:

Excluir um modelo
^^^^^^^^^^^^^^^^^

Selecione o ícone de lixeira (**Excluir**) do modelo. A confirmação **Excluir modelo?** diz "Excluir o modelo 'glm_v1'? Isso o remove do projeto e exclui os seus arquivos. Esta ação não pode ser desfeita." Selecione **Excluir** para confirmar.

O modelo é removido do projeto e os arquivos dele são excluídos. As predições já feitas com ele permanecem no projeto, com os seus mapas: exclua-as na etapa `Inferência <risk-inference_>`_ se não forem mais necessárias. O conjunto de dados e a amostra não são alterados.

Arquivos gravados
^^^^^^^^^^^^^^^^^

Os modelos são salvos na pasta do projeto, ``module_results/spatial_risk_module/<project>/``, em uma pasta por família:

.. list-table::
    :header-rows: 1
    :widths: 24 76

    *   -   Família
        -   Arquivos
    *   -   **Referência (JNR)**
        -   ``rmj_bm/<dataset>/tab_dist.csv`` (o desmatamento acumulado por distância) e ``perc_dist_<dataset>.png`` (a curva dele).
    *   -   **Janela móvel**
        -   ``rmj_mw/<dataset>/tab_dist.csv``, ``perc_dist_<dataset>.png`` e um ``ldefrate_mw_<size>.tif`` por tamanho de janela (a taxa local de desmatamento).
    *   -   **GLM (Regressão logística)**
        -   ``far_glm/glm_<name>_<date>_<time>.pickle`` (o modelo ajustado) e ``samples_glm_<name>.csv`` (a tabela de treinamento: as camadas do conjunto de dados lidas nos pontos da amostra).
    *   -   **Random Forest**
        -   ``far_rf/rf_<name>_<date>_<time>.pickle`` e ``samples_rf_<name>.csv``.
    *   -   **iCAR (modelo espacial bayesiano)**
        -   ``far_icar/icar_<name>_<date>_<time>.pickle``, ``samples_icar_<name>.csv`` e ``rho_<name>_<date>_<time>.tif`` (o efeito espacial interpolado).

.. attention::

    Os arquivos de um modelo de janela móvel ou JNR ficam em uma pasta com o nome do conjunto de dados, não do modelo. Dois modelos de janela móvel (ou dois modelos JNR) treinados com o mesmo conjunto de dados compartilham essa pasta: o segundo treinamento sobrescreve a tabela de distâncias e os rasters dos tamanhos de janela que eles têm em comum, e excluir um dos dois modelos exclui os arquivos de ambos. Mantenha um modelo de janela móvel e um modelo JNR por conjunto de dados, com todos os tamanhos de janela necessários nele.

.. _risk-train-messages:

Mensagens comuns
^^^^^^^^^^^^^^^^

Exibidas em vermelho na caixa de diálogo **Novo modelo**:

"Digite um nome de modelo (letras, números, - ou _)."
    O **Nome do modelo** está vazio ou não contém nenhum dos caracteres permitidos.

"Um modelo chamado 'v1' está sendo treinado — aguarde terminar ou escolha outro nome."
    Um treinamento com essa família e esse nome ainda está em execução. Aguarde a linha dele passar a "pronto", ou mude o nome.

"Selecione um conjunto de dados válido." ou "Selecione uma amostra válida."
    Nada foi escolhido em **Conjunto de dados** ou **Amostra**, ou o item escolhido não está mais no projeto. No caso de uma amostra, crie uma antes na etapa `Amostragem <risk-sampling_>`_.

"Os modelos MW e JNR precisam como alvo de uma camada de mudança com ano inicial e final no nome (ex.: forest_loss_2015_2020); '…' não tem. Use GLM, RF ou iCAR para este conjunto de dados."
    O nome do alvo do conjunto de dados não contém dois anos. Escolha um conjunto de dados cujo alvo seja uma camada de mudança entre dois anos, ou outra família.

"Selecione uma camada para 'Variável de floresta'."
    Um campo em **Variáveis** está vazio. Todos são obrigatórios.

"'Variável de floresta' = '…' não é uma variável preditora do conjunto de dados '…'."
    A camada escolhida em **Variáveis** pertence a outro conjunto de dados: o conjunto de dados foi trocado depois que a camada foi escolhida. Escolha a camada de novo.

"A fórmula do modelo ainda está sendo gerada — aguarde um momento e tente novamente."
    O aplicativo ainda está escrevendo a fórmula do conjunto de dados selecionado. Selecione **Adicionar** de novo depois de um momento.

"A fórmula precisa ter a forma '<termos do alvo> ~ <termos preditores>' com exatamente um '~'."
    A fórmula está vazia, não tem ``~`` ou tem vários, ou não tem nada em um dos lados.

"Não foi possível interpretar a fórmula: …"
    A fórmula não é sintaxe Patsy válida, por exemplo um parêntese não fechado. O final da mensagem indica o problema.

"O lado esquerdo precisa incluir o alvo do conjunto de dados '…'." ou "Somente o alvo e 'trial' são permitidos no lado esquerdo; remova: …"
    Restaure o lado esquerdo escrito pelo aplicativo: ``I(<target>) + trial``.

"Não permitido no lado direito: … ('trial' e o alvo pertencem ao lado esquerdo; 'cell' é adicionado automaticamente pelo iCAR)."
    Remova do lado direito os termos indicados.

"Variáveis desconhecidas para este conjunto de dados: …"
    A fórmula cita uma camada que não é uma variável preditora do conjunto de dados selecionado. Corrija o nome, ou adicione a camada ao conjunto de dados na etapa `Conjunto de dados <risk-dataset_>`_.

Exibidas em vermelho abaixo de uma linha "falhou" (selecione **detalhes** para ver o texto completo):

"The forest-loss layer '…' is not binary: its values range from … to …, but only 0 and 1 are allowed (1 = deforested, 0 = not). …"
    A camada escolhida como **Variável de perda florestal** não é uma camada 0/1: por exemplo, uma camada com um valor por período, uma porcentagem, ou um valor de preenchimento que não está declarado como o nodata do raster. Escolha uma camada binária de perda florestal.

"The forest-loss layer '…' has no deforested pixels: no pixel holds the value 1, so there is nothing to train on. …"
    Verifique se a camada e o período corretos foram escolhidos.

"Increase maximal distance defined in argument 'dist_bins'."
    Para um modelo JNR ou de janela móvel: o **Limiar de desmatamento (%)** não é atingido dentro de 5000 m da borda da floresta, a maior distância que o aplicativo procura. Treine de novo com um limiar mais baixo e verifique se a **Variável de borda da floresta** é a distância até a borda da floresta no início do período.

"'win_size' must be an odd number." ou "'win_size' must be lower or equal to 'blk_rows'."
    Um valor de **Tamanhos de janela (px, separados por vírgula)** é par, ou maior que **Linhas por bloco**. Corrija a lista, ou aumente **Linhas por bloco**.

"Layer '…' was harmonized before the app stored the categories of categorical layers. Harmonize it again in the Harmonization step."
    Uma variável preditora categórica do conjunto de dados não tem categorias armazenadas. Harmonize a camada de novo na etapa `Harmonização <risk-harmonization_>`_ e depois treine novamente.

"Erro desconhecido"
    O treinamento falhou sem um texto de erro. Treine de novo; se falhar outra vez, verifique as camadas do conjunto de dados nas etapas anteriores.

Exibidas na aba **Estatísticas**:

"Lendo as estatísticas do arquivo do modelo salvo…"
    O modelo foi treinado antes de o aplicativo registrar estatísticas: o aplicativo lê o que consegue dos arquivos do modelo. Nada é alterado no projeto.

"Nenhuma estatística armazenada para este modelo. Ele foi treinado antes de as estatísticas serem registradas e nada recuperável foi encontrado no disco."
    Treine o modelo de novo para obter as estatísticas dele. Para um modelo iCAR, a aba acrescenta "Os intervalos de credibilidade exigem as amostras da posteriori, que não foram mantidas — treine novamente para calculá-los."

"A tabela de distâncias (tab_dist.csv) não está mais no disco — treine novamente para gerá-la de novo."
    O arquivo por trás da curva de distância de um modelo JNR ou de janela móvel foi excluído, por exemplo junto com outro modelo treinado com o mesmo conjunto de dados. Treine o modelo de novo para recuperar a curva.

.. _risk-inference:

Inferência
----------

Um modelo treinado é um conjunto de regras; uma *predição* é o mapa que essas regras produzem para uma data. A etapa **Inferência** aplica um modelo da etapa `Treinar <risk-train_>`_ às camadas de um `conjunto de dados <risk-dataset_>`_ e grava um *mapa de risco*: um raster em que cada pixel guarda um risco relativo do evento do alvo do conjunto de dados (o desmatamento, por exemplo), de 1 (o mais baixo) para cima. O conjunto de dados define a data: aplique o modelo ao conjunto de dados do período de calibração para verificá-lo, ao de um período posterior para validá-lo, ou às camadas mais recentes para fazer uma projeção.

A etapa também importa um mapa de risco feito fora do aplicativo, para que ele possa ser exibido no mapa e avaliado em `Avaliação <risk-evaluation_>`_ ao lado das predições do próprio aplicativo.

A etapa fica bloqueada até que o projeto tenha um modelo. Até lá, sua aba mostra "Treine primeiro um modelo".

.. shot: inference-list | The Inference step of the demo project martinique: the description line, the New prediction button and the Predictions (8) table (jnr_v1__calibration, mw_v1__calibration, which holds the two windows, then the calibration and validation predictions of glm_v1, rf_v1 and icar_v1), each row with its dataset under the name, its model chip, the "ready" status and the map / Details / Delete icons; one row shown on the map. Crop to the step panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/inference-list.png
    :alt: A etapa Inferência com três predições

A lista de predições
^^^^^^^^^^^^^^^^^^^^

Abaixo do botão **Nova predição**, a tabela **Predições** tem uma linha por predição. Uma execução de janela móvel que gravou vários mapas (um por tamanho de janela) ocupa uma única linha. Uma lista vazia mostra "Nenhuma predição ainda — execute um modelo acima."

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Parte da linha
        -   Descrição
    *   -   **Nome**
        -   O nome da predição e, abaixo dele, o conjunto de dados sobre o qual ela foi calculada. Um raster importado mostra "imported" no lugar do conjunto de dados.
    *   -   **Modelo**
        -   O modelo que gerou o mapa. Para um raster importado, o nome com que ele foi importado.
    *   -   **Status**
        -   "em execução" enquanto o mapa é calculado ou importado, "pronto" quando ele está salvo no projeto, ou "falhou". Uma linha que falhou mostra o erro em vermelho abaixo dela; quando o texto estiver cortado, selecione **detalhes** para lê-lo por inteiro.
    *   -   **Mostrar no mapa** / **Remover do mapa**
        -   Adiciona a predição ao mapa ou a retira dele (consulte `Mostrar uma predição no mapa <risk-inference-map_>`_). Enquanto a camada é preparada, o ícone é uma ampulheta.
    *   -   **Detalhes**
        -   Abre um resumo, somente para leitura, de como a predição foi produzida (consulte `Detalhes de uma predição <risk-inference-details_>`_).
    *   -   **Excluir**
        -   Exclui a predição (consulte `Excluir uma predição <risk-inference-delete_>`_).
    *   -   **Editar**
        -   Apenas em uma linha que falhou: reabre o formulário com os valores da execução que falhou. Adicioná-la de novo inicia uma nova execução e remove a linha que falhou.
    *   -   **Dispensar**
        -   Apenas em uma linha que falhou: remove a linha da lista. Nada é excluído do projeto.

Uma linha em execução não tem ações: uma execução não pode ser interrompida depois de iniciada. Cada execução também aparece como uma notificação de tarefa, com o título "Predizendo: … em …" para a execução de um modelo ou "Importando a predição '…'" para uma importação.

.. _risk-inference-new:

Criar uma predição
^^^^^^^^^^^^^^^^^^

.. shot: inference-form-model | The "New prediction" dialog with Source = Run a model, Trained model = glm_v1, Dataset = validation, Mask layer = forest_tmf (2010), and the Prediction name glm_v1__validation__forest_tmf_2010 suggested from them with its "Will be saved as '…'." line. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/inference-form-model.png
    :alt: O diálogo Nova predição configurado para executar um modelo GLM

1.  Selecione **Nova predição**.
2.  Deixe **Origem** em **Executar um modelo**.
3.  Escolha o **Modelo treinado** e, em seguida, o **Conjunto de dados** ao qual aplicá-lo.
4.  Preencha os campos que dependem do modelo (veja a tabela abaixo): **Camada de máscara** para um modelo GLM, Random Forest ou iCAR, **Tamanhos de janela** para um modelo de janela móvel.
5.  Confira o **Nome da predição** e selecione **Adicionar**.

O diálogo se fecha e a nova linha aparece na lista como "em execução". Várias predições podem ser executadas ao mesmo tempo.

.. list-table::
    :header-rows: 1
    :widths: 22 48 30

    *   -   Campo
        -   O que faz
        -   Valor padrão e limites
    *   -   **Origem**
        -   **Executar um modelo** calcula um mapa com um modelo do projeto. **Importar um raster** traz um mapa feito em outro lugar (consulte `Importar um mapa de risco <risk-inference-import_>`_).
        -   **Executar um modelo**.
    *   -   **Modelo treinado**
        -   O modelo que calcula o mapa de risco.
        -   Obrigatório. Lista os modelos da etapa `Treinar <risk-train_>`_.
    *   -   **Conjunto de dados**
        -   O conjunto de dados a cujas camadas o modelo é aplicado. Ele define a data do mapa: o modelo lê as variáveis explicativas do conjunto de dados, e os modelos de referência e de janela móvel também leem o seu alvo.
        -   Obrigatório. O conjunto de dados precisa de um alvo e deve conter todas as variáveis que o modelo usa, com os mesmos nomes do treinamento.
    *   -   **Tamanhos de janela**
        -   Apenas para um modelo de janela móvel: os tamanhos de janela treinados a executar, mostrados como chips, por exemplo "5×5". Cada janela selecionada grava o seu próprio mapa de risco.
        -   Todas as janelas do modelo. Pelo menos uma.
    *   -   **Camada de máscara**
        -   Apenas para um modelo GLM, Random Forest ou iCAR: um raster harmonizado que limita onde o modelo prediz. Os pixels em que esse raster vale 0 ou nodata não recebem valor de risco. A escolha habitual é a cobertura florestal no início do período, para que apenas a floresta receba um risco. **Sem máscara (predizer em todos os lugares)** prediz em todos os pixels em que todas as variáveis explicativas têm dados.
        -   Obrigatório: escolha uma camada ou **Sem máscara (predizer em todos os lugares)**. Quando o projeto tem exatamente uma camada de cobertura florestal de Hansen, ela vem pré-selecionada; caso contrário, o campo começa vazio. Todos os rasters harmonizados são oferecidos, exceto os alvos de desmatamento que cobrem um intervalo de anos.
    *   -   **Nome da predição**
        -   O nome da predição nas listas e nos seus arquivos.
        -   Sugerido como o modelo, o conjunto de dados e (para um modelo com máscara) a máscara, unidos por dois sublinhados; uma execução sem máscara termina em ``nomask``. Letras, dígitos, ``-`` e ``_`` são mantidos; qualquer outro caractere vira ``_``. A linha abaixo do campo mostra o nome com que a predição é salva.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/mask.gif
    :alt: Um modelo aplicado sem máscara dá um risco a cada pixel onde as suas variáveis preditoras têm dados, incluindo as terras já desmatadas e a cidade; com a floresta no início do período como máscara, só os pixels de floresta recebem um risco e os outros nenhum

Para um modelo de janela móvel, a predição é salva uma vez por janela, com ``_w`` e o tamanho da janela acrescentados ao nome (por exemplo ``mw_v1__validation_w5`` e ``mw_v1__validation_w11``); a linha abaixo do nome lista todos eles.

Quando o nome já está em uso, a linha abaixo do campo avisa que a criação vai substituí-lo, e **Adicionar** pede confirmação (**Substituir o existente?**) antes de sobrescrever o raster existente. Um nome usado por uma predição que ainda está em execução é recusado. Para manter os dois mapas, digite outro nome.

O que cada modelo precisa do conjunto de dados
""""""""""""""""""""""""""""""""""""""""""""""

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Modelo
        -   O que a execução lê
    *   -   GLM, Random Forest
        -   As variáveis explicativas do conjunto de dados citadas na fórmula do modelo. O alvo do conjunto de dados fornece apenas a grade da saída.
    *   -   iCAR
        -   O mesmo, mais o raster de efeitos aleatórios espaciais (rho) gravado no treinamento. Esse raster é mais grosseiro que a grade do projeto: na predição, ele é reamostrado para cada pixel por interpolação bilinear e somado ao preditor linear do modelo.
    *   -   Referência (JNR)
        -   O alvo do conjunto de dados (o desmatamento durante o período do conjunto de dados) e as três camadas escolhidas no treinamento: floresta no início do período, distância até a borda da floresta e subjurisdições. O conjunto de dados deve conter camadas com esses nomes.
    *   -   Janela móvel
        -   O alvo do conjunto de dados e as camadas de floresta e de distância até a borda da floresta escolhidas no treinamento, mais as taxas locais de desmatamento calculadas no treinamento para cada janela.

Os modelos de referência e de janela móvel calculam uma tabela de taxas de desmatamento ao longo do período do conjunto de dados, por isso precisam da duração desse período. O aplicativo a lê no nome do alvo do conjunto de dados, como a diferença entre os dois primeiros anos de quatro dígitos que ele contém (``…_2010_2020`` dá dez anos). O alvo deve ser uma camada binária: 1 para desmatado, 0 para não desmatado.

.. _risk-inference-output:

O que uma execução grava
^^^^^^^^^^^^^^^^^^^^^^^^

Toda predição é um GeoTIFF de banda única, com números inteiros de 1 a 65535 na grade do projeto e 0 como nodata. Um valor mais alto significa um risco mais alto. O aplicativo não grava um raster de probabilidade separado: os valores abaixo são a única saída.

.. list-table::
    :header-rows: 1
    :widths: 22 48 30

    *   -   Modelo
        -   Valores do mapa de risco
        -   Arquivos, na pasta do projeto
    *   -   GLM, Random Forest, iCAR
        -   A probabilidade de desmatamento predita, esticada linearmente de 0–1 para 1–65535 (uma probabilidade de um em um milhão ou menos dá 1, uma probabilidade de 1 dá 65535). 0 onde uma variável explicativa não tem dados ou onde a máscara exclui o pixel.
        -   ``far_glm``, ``far_rf`` ou ``far_icar``, depois uma pasta com o nome da predição e, por fim, ``<dataset>.tif``.
    *   -   Referência (JNR)
        -   Classes de vulnerabilidade por subjurisdição: o número da classe multiplicado por 1000, mais o número da subjurisdição, de 1001 a 30999. As classes seguem a distância até a borda da floresta (faixas definidas no treinamento). 0 fora da floresta no início do período.
        -   ``rmj_bm``, depois uma pasta com o nome da predição e, por fim, ``prob_bm_<dataset>.tif`` e ``defrate_cat_bm_<dataset>.csv``.
    *   -   Janela móvel
        -   A taxa local de desmatamento calculada no treinamento para aquela janela, em classes de 1 a 65535. Os pixels mais distantes da borda da floresta do que o limiar de distância encontrado no treinamento recebem a classe 1, a mais baixa. 0 fora da floresta no início do período.
        -   ``rmj_mw``, depois uma pasta com o nome da predição, depois uma pasta com o nome do conjunto de dados e, por fim, ``prob_mw_<window>_<dataset>.tif`` e ``defrate_cat_mw_<window>_<dataset>.csv`` para cada janela.

As execuções de referência e de janela móvel também gravam uma *tabela de taxas de desmatamento* ao lado de cada mapa (``defrate_cat_*.csv``), com uma linha por classe do mapa. É ela que a `Alocação de desmatamento <risk-allocation_>`_ lê para converter o mapa em hectares. Suas colunas:

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Coluna
        -   Conteúdo
    *   -   ``cat``
        -   A classe (o valor de pixel do mapa de risco).
    *   -   ``nfor``
        -   Pixels da classe que eram floresta no início do período do conjunto de dados.
    *   -   ``ndefor``
        -   Pixels da classe desmatados durante o período.
    *   -   ``rate_obs``
        -   A taxa anual de desmatamento observada da classe: 1 − (1 − ``ndefor``/``nfor``) elevado à potência 1/anos.
    *   -   ``rate_mod``
        -   A taxa relativa dada pelo modelo. Janela móvel: o número da classe convertido linearmente de volta em uma taxa entre um em um milhão e 1, e 0 para a classe 1. Referência: ``ndefor``/``nfor``.
    *   -   ``rate_abs``
        -   ``rate_mod`` multiplicada por um fator de correção único para todo o mapa, escolhido para que as taxas aplicadas à floresta de cada classe reproduzam o desmatamento total observado no período.
    *   -   ``time_interval``, ``pixel_area``
        -   A duração do período em anos e a área de um pixel em hectares.
    *   -   ``defor_dens``
        -   O desmatamento esperado por pixel e por ano, em hectares: ``rate_abs`` × ``pixel_area`` / ``time_interval``.

A tabela de referência lista apenas as classes que contêm floresta. Uma execução GLM, Random Forest ou iCAR não grava essa tabela; a `Avaliação <risk-evaluation_>`_ calcula uma para cada mapa que avalia.

.. _risk-inference-import:

Importar um mapa de risco
^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: inference-form-import | The "New prediction" dialog with Source = Import a raster, a GeoTIFF picked in Select raster file, Value scale = Probability 0..1 (rescaled to 1..65535), the "What the import expects" list, and the Prediction name suggested from the file name with its "Will be saved as '…'." line. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/inference-form-import.png
    :alt: O diálogo Nova predição configurado para importar um raster

Um mapa de risco produzido fora do aplicativo (por exemplo, com o plugin deforisk no QGIS) torna-se uma predição do projeto. Antes, o projeto precisa do seu raster de referência, que é definido na etapa `Harmonização <risk-harmonization_>`_: a importação é colocada nessa grade.

1.  Selecione **Nova predição** e escolha **Importar um raster** em **Origem**.
2.  Em **Selecionar arquivo raster**, escolha o arquivo na sua pasta do SEPAL.
3.  Escolha a **Escala de valores** do arquivo.
4.  Confira o **Nome da predição** e selecione **Adicionar**.

.. list-table::
    :header-rows: 1
    :widths: 22 48 30

    *   -   Campo
        -   O que faz
        -   Valor padrão e limites
    *   -   **Selecionar arquivo raster**
        -   O mapa de risco a importar.
        -   Um GeoTIFF (``.tif`` ou ``.tiff``) com exatamente uma banda numérica e um sistema de referência de coordenadas. Qualquer projeção e tamanho de pixel: o arquivo é reprojetado para a grade do projeto com reamostragem por vizinho mais próximo.
    *   -   **Escala de valores**
        -   Como os valores do arquivo são lidos. **Probabilidade 0..1 (reescalada para 1..65535)**: os valores são probabilidades e são esticados para a escala do aplicativo, como a saída de um GLM. **Escala de risco 1..65535 (usada como está)**: os valores já estão na escala do aplicativo; são arredondados para números inteiros e mantidos.
        -   Obrigatório, sem valor padrão. Os valores do arquivo devem caber na escala escolhida (consulte `Mensagens comuns <risk-inference-messages_>`_).
    *   -   **Nome da predição**
        -   O nome do mapa importado nas listas.
        -   Sugerido a partir do nome do arquivo. Espaços viram hifens; caracteres que não sejam letras, dígitos, ``.``, ``-`` e ``_`` são descartados. Uma importação nunca substitui uma predição: quando o nome já existe, acrescenta-se ``-2``, ``-3`` e assim por diante, e a linha abaixo do campo mostra o nome que a importação recebe.

Como os valores são lidos:

-   Os pixels com o valor nodata do arquivo e os pixels fora da extensão do arquivo ficam fora do mapa.
-   Na escala de risco, 0 é nodata.
-   Na escala de probabilidade, 0 é um valor real, a probabilidade mais baixa, e é mantido (torna-se 1).
-   Um valor mais alto deve significar um risco mais alto.

O arquivo é verificado em duas fases. Quando **Adicionar** é selecionado, o diálogo verifica se ele abre, se tem uma banda e se tem um sistema de referência de coordenadas; um problema é mostrado em vermelho no diálogo, que permanece aberto. A faixa de valores é verificada depois, pela linha em execução, porque exige ler o arquivo inteiro: um arquivo que não cabe na escala escolhida resulta em uma linha "falhou" com o motivo. Use **Editar** nessa linha para mudar a escala ou o arquivo.

O mapa importado é gravado na pasta ``imported_predictions`` do projeto, como um raster do mesmo tipo que as predições do próprio aplicativo. O arquivo original não é alterado.

.. _risk-inference-map:

Mostrar uma predição no mapa
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. shot: inference-map | The map of the demo project with a GLM prediction shown: the green-orange-red-black risk ramp over Martinique and the legend "Deforestation risk" with its "Lower risk" and "Higher risk" ends. Include the Predictions row with its map icon on. Crop to the map and the row.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/inference-map.png
    :alt: Uma predição exibida no mapa com a sua legenda

Selecione **Mostrar no mapa** em uma linha "pronto". Na primeira vez, o aplicativo pode construir uma cópia do raster em resolução reduzida para desenhá-lo rapidamente, o que leva um momento em uma área grande: o ícone é uma ampulheta até que a camada esteja no mapa. Selecione **Remover do mapa** para retirá-la. Uma linha de janela móvel adiciona ou remove todos os seus mapas de uma vez. A vista do mapa não se move: aproxime você mesmo a área de interesse.

As cores são fixas para cada tipo de modelo, de modo que dois mapas do mesmo tipo possam ser comparados diretamente. Todas as rampas vão do verde ao preto, passando pelo laranja e pelo vermelho; elas diferem nos pontos em que as cores mudam:

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   Predição
        -   Rampa de cores
    *   -   GLM, Random Forest, iCAR, raster importado
        -   Verde em 1, laranja em 39322, vermelho em 52429, preto em 65535 (probabilidades de cerca de 0, 0,6, 0,8 e 1).
    *   -   Referência (JNR)
        -   Verde-escuro em 1001, verde em 2000, laranja em 10000, vermelho em 20000, preto em 30999: a cor segue a classe de vulnerabilidade.
    *   -   Janela móvel
        -   Verde-escuro em 1, verde em 2, laranja em 200, vermelho em 2000, preto em 65535: a maior parte da rampa é dedicada às classes baixas, onde está a maioria dos pixels.

Os pixels sem valor (0) são transparentes.

A legenda do mapa tem o título **Risco de desmatamento** e mostra a rampa entre **Menor risco** e **Maior risco**. Ela não traz números, porque os valores dos pixels são relativos. Quando há várias camadas no mapa, a legenda lista a predição pelo nome; os mapas de uma linha de janela móvel são listados um a um.

.. _risk-inference-details:

Detalhes de uma predição
^^^^^^^^^^^^^^^^^^^^^^^^

Selecione **Detalhes** em uma linha "pronto" para abrir um diálogo somente para leitura, cujo título é o nome da predição, que explica como o mapa foi produzido. Os valores foram salvos com a predição quando ela foi gravada: eles permanecem os mesmos quando o modelo é treinado de novo, renomeado ou excluído depois.

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Parte
        -   Conteúdo
    *   -   **Origem** e **Criada em**
        -   **Executar um modelo** ou **Importar um raster**, e a data e a hora da execução.
    *   -   **Modelo**
        -   O tipo de modelo (**Modelo treinado**), o seu **Nome do modelo** e as escolhas feitas no formulário: **Camada de máscara** para uma execução GLM, Random Forest ou iCAR, **Tamanhos de janela** para uma execução de janela móvel. **Parâmetros avançados** expande a **Fórmula do modelo** e os parâmetros com que o modelo foi treinado.
    *   -   **Conjunto de dados**
        -   O **Conjunto de dados** ao qual o modelo foi aplicado, o seu **Alvo** e as suas **Variáveis explicativas**.
    *   -   **Saída**
        -   O caminho do raster (**Raster de saída**), ou uma linha por janela (por exemplo **Janela 5**) para uma execução de janela móvel.

Para um raster importado, o diálogo mostra "Este raster foi importado; não foi produzido por um modelo deste projeto." e exibe a **Escala de valores** escolhida, o **Arquivo de origem**, o seu **CRS de origem**, a **Resolução de origem**, o **Tipo de dado de origem** e a **Faixa de valores de origem**, e depois o **Raster de saída**.

Selecione **Fechar** para sair do diálogo.

.. _risk-inference-delete:

Excluir uma predição
^^^^^^^^^^^^^^^^^^^^

Selecione **Excluir** na linha e confirme no diálogo **Excluir predições?**. A predição é removida do projeto e o seu raster é excluído do disco; uma linha de janela móvel exclui os mapas de todas as suas janelas, e o diálogo informa quantos rasters serão removidos. Uma predição exibida no mapa é retirada dele antes. Esta ação não pode ser desfeita.

As avaliações já salvas mantêm suas tabelas e gráficos. As tabelas de taxas de desmatamento gravadas ao lado de um mapa de referência (JNR) ou de janela móvel permanecem no disco.

.. _risk-inference-messages:

Mensagens comuns
^^^^^^^^^^^^^^^^

"Selecione um modelo treinado válido." ou "Selecione um conjunto de dados válido."
    Escolha um valor em **Modelo treinado** e em **Conjunto de dados**.

"Atribua uma camada de máscara ou escolha 'Sem máscara'."
    Uma execução GLM, Random Forest ou iCAR exige uma decisão sobre a máscara. Escolha uma camada em **Camada de máscara**, ou **Sem máscara (predizer em todos os lugares)**.

"Selecione pelo menos um tamanho de janela."
    Mantenha pelo menos um chip em **Tamanhos de janela**.

"Digite um nome de predição (letras, números, - ou _)."
    O nome está vazio ou não contém nenhuma letra nem dígito.

"Uma predição chamada '…' está sendo gerada — aguarde terminar ou escolha outro nome."
    Uma linha em execução já usa esse nome. Aguarde o término ou digite outro nome.

"Faltam no conjunto de dados '…' variáveis usadas pelo modelo '…': …. Adicione-as ao conjunto de dados com os mesmos nomes usados no treinamento ou escolha outro conjunto de dados."
    Falta ao conjunto de dados uma variável da fórmula do modelo. Adicione as variáveis citadas ao conjunto de dados na etapa `Conjunto de dados <risk-dataset_>`_, com os nomes usados no treinamento, ou escolha um conjunto de dados que as contenha.

"Dataset '…' has no target set."
    Atribua um alvo ao conjunto de dados na etapa `Conjunto de dados <risk-dataset_>`_.

"Cannot derive time_interval from target '…'."
    Uma execução de referência (JNR) ou de janela móvel lê a duração do período no nome do alvo do conjunto de dados, que deve conter dois anos de quatro dígitos (o início e o fim do período). Escolha um conjunto de dados cujo alvo tenha um nome nesse formato.

"The forest-loss layer '…' is not binary: its values range from … to …, but only 0 and 1 are allowed (1 = deforested, 0 = not)."
    O alvo do conjunto de dados não é uma camada de desmatamento 0/1. A mensagem lista as causas habituais: uma camada com uma classe por período, uma camada percentual ou contínua, ou um valor de preenchimento, como 255, que não está declarado como nodata.

"The forest-loss layer '…' has no deforested pixels: …"
    Nenhum pixel do alvo tem o valor 1. Verifique se a camada e o período corretos foram escolhidos.

"JNRBenchmarkModel requires feature '…' but it was not found in the dataset features."
    Falta ao conjunto de dados uma das camadas com que o modelo de referência (JNR) foi treinado (floresta, distância até a borda da floresta ou subjurisdições). A mensagem lista as camadas que o conjunto de dados tem. Adicione a camada que falta ao conjunto de dados com o mesmo nome.

"Defina o raster de referência na etapa de Harmonização antes de importar uma predição: a importação é reprojetada para essa grade."
    O projeto ainda não tem raster de referência. Defina-o na etapa `Harmonização <risk-harmonization_>`_ e depois importe.

"Selecione um arquivo raster para importar.", "Informe um nome para a predição importada." ou "Escolha a escala de valores do raster."
    Preencha o campo indicado pela mensagem.

"The raster has … bands; a prediction must have exactly one."
    Exporte apenas a banda de risco para um GeoTIFF e importe esse arquivo.

"The raster has no coordinate reference system, so it cannot be placed on the project grid. Assign a CRS to the file first."
    Atribua o sistema de referência de coordenadas em um SIG e importe de novo.

"Values range from … to …, but the raster was declared as probabilities 0..1. Either pick the 1..65535 risk scale or rescale the file."
    O arquivo contém valores acima de 1. Use **Editar** na linha que falhou e escolha **Escala de risco 1..65535 (usada como está)**, ou reescale o arquivo para 0–1.

"Values range from … to …, at or below 1, but the raster was declared on the 1..65535 risk scale — that is a probability raster. Pick the probability 0..1 scale instead."
    Use **Editar** na linha que falhou e escolha **Probabilidade 0..1 (reescalada para 1..65535)**.

"Values range from … to …, above the 1..65535 risk scale. Rescale the file first."
    Reescale o arquivo para que o seu valor mais alto seja 65535 ou menos.

"The raster holds negative values (range … to …); a risk map cannot. Check that fill values are declared as the raster's nodata."
    Um valor de preenchimento, como -9999, é lido como dado. Declare-o como o valor nodata do arquivo e importe de novo.

"The raster is constant (range … to …, every pixel is the same value); it carries no risk information."
    Verifique se o arquivo e a banda corretos foram exportados.

"Não foi possível exibir a predição no mapa: …"
    Não foi possível adicionar nem remover a camada. O texto após os dois-pontos indica a causa, por exemplo um arquivo raster que não está mais no disco.

.. _risk-evaluation:

Avaliação
---------

A etapa **Avaliação** mede o quanto os mapas de risco correspondem ao que aconteceu. Ela sobrepõe à área uma grade grosseira de células quadradas e compara, célula por célula, a área do evento (o desmatamento, por exemplo) que um mapa prediz com a área observada ao longo de um período, como na validação da ferramenta de mapeamento de risco do Jurisdictional and Nested REDD+ (JNR). Os campos e os gráficos falam de desmatamento e de floresta, qualquer que seja o evento (consulte `Eventos diferentes do desmatamento <risk-background-events_>`_). Todos os mapas de uma avaliação são avaliados contra a mesma camada observada, a *referência*, de modo que mapas de modelos e conjuntos de dados diferentes são comparados em condições iguais.

A etapa fica bloqueada até que o projeto tenha uma predição. Até lá, sua aba mostra "Execute a inferência para criar predições".

.. shot: evaluation-list | The Evaluation step of the demo project: the description line with its information icon, the New evaluation button and the Saved evaluations (1) table with its one row (truth loss_forest_tmf_2010_2020 with "… minutes ago" under it, 9 maps, the "ready" status, the Details and Delete icons). Crop to the step panel.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/evaluation-list.png
    :alt: A etapa Avaliação com duas avaliações salvas

A lista de avaliações
^^^^^^^^^^^^^^^^^^^^^

O ícone de informação ao lado da descrição abre **Sobre a avaliação de mapas**, um breve lembrete das entradas e dos quatro índices.

Abaixo do botão **Nova avaliação**, a tabela **Avaliações salvas** tem uma linha por execução, da mais antiga para a mais recente. As execuções são salvas com o projeto. Uma lista vazia mostra "Nenhuma avaliação salva ainda — execute uma acima."

.. list-table::
    :header-rows: 1
    :widths: 25 75

    *   -   Parte da linha
        -   Descrição
    *   -   **Referência**
        -   O nome da camada de referência, seguido do seu ano, quando ela tem um. Abaixo dele, quando a execução foi iniciada: "agora mesmo", "há 12 minutos", "há 3 horas", "há 5 dias", ou a data depois de 30 dias.
    *   -   **Mapas**
        -   O número de mapas que a execução devia avaliar.
    *   -   **Status**
        -   "em execução", "pronto" quando os resultados estão salvos, ou "falhou", com o erro em vermelho abaixo da linha.
    *   -   **Detalhes**
        -   Abre os resultados (consulte `Ler os resultados <risk-evaluation-results_>`_).
    *   -   **Excluir**
        -   Exclui a execução (consulte `Excluir uma avaliação <risk-evaluation-delete_>`_).
    *   -   **Dispensar**
        -   Apenas em uma linha que falhou: remove a linha da lista.

A mesma referência pode ser avaliada várias vezes: cada execução tem a sua própria linha e mantém os seus próprios arquivos. Uma execução não pode ser interrompida depois de iniciada; ela também aparece como uma notificação de tarefa com o título "Avaliando predições (…)".

.. _risk-evaluation-new:

Criar uma avaliação
^^^^^^^^^^^^^^^^^^^

.. shot: evaluation-form | The "New evaluation" dialog of the demo project with Truth — observed deforestation = loss_forest_tmf_2010_2020, Forest at period start = forest_tmf (2010), Interval (years) = 10 with its hint, Maps to evaluate (empty = all) left empty, Cell size(s) = "50, 100", the four metrics as chips and Recompute defrate on. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/evaluation-form.png
    :alt: O diálogo Nova avaliação preenchido para o período de 2010 a 2020

1.  Selecione **Nova avaliação**.
2.  Em **Referência — desmatamento observado**, escolha a camada do desmatamento observado durante o período em relação ao qual validar.
3.  Confira **Floresta no início do período** e **Intervalo (anos)**, que o aplicativo preenche a partir da referência quando consegue.
4.  Em **Mapas a avaliar (vazio = todos)**, escolha as predições a avaliar, ou deixe o campo vazio para avaliar todas.
5.  Defina os tamanhos de célula e as demais opções e selecione **Adicionar**.

A execução aparece na lista como "em execução". Um problema no formulário é mostrado em vermelho no diálogo, que permanece aberto.

.. list-table::
    :header-rows: 1
    :widths: 24 46 30

    *   -   Campo
        -   O que faz
        -   Valor padrão e limites
    *   -   **Referência — desmatamento observado**
        -   O raster do desmatamento ocorrido durante o período de validação: 1 onde houve perda de floresta, qualquer outro valor no restante.
        -   Obrigatório. Lista todas as camadas harmonizadas do projeto, com o ano, quando houver.
    *   -   **Floresta no início do período**
        -   A cobertura florestal no início desse período: 1 para floresta. Ela define a floresta que podia ser perdida, de modo que apenas essa floresta (e os pixels perdidos na referência) é contada.
        -   Obrigatório, e diferente da referência. Começa na primeira camada de cobertura florestal de Hansen do projeto. Quando um alvo de desmatamento predefinido é escolhido como referência, o campo muda para a camada de floresta correspondente (mesma definição de floresta, ano inicial do alvo), se o projeto a tiver.
    *   -   **Intervalo (anos)**
        -   A duração do período de validação.
        -   Lido no nome da referência como a diferença entre os seus dois primeiros anos de quatro dígitos; editável. Um número inteiro maior que zero.
    *   -   **Mapas a avaliar (vazio = todos)**
        -   As predições a avaliar. Cada item mostra o tipo de modelo (com o tamanho da janela, para um mapa de janela móvel), o nome da predição e, depois, o seu conjunto de dados.
        -   Vazio, o que significa todas as predições do projeto.
    *   -   **Tamanho(s) de célula — grade grosseira (pixels)**
        -   O lado das células quadradas da grade, em pixels da grade do projeto. Informe vários tamanhos, separados por vírgulas ou espaços, para ver como os resultados mudam com a escala: cada tamanho acrescenta uma linha por mapa aos resultados.
        -   ``300``. Números inteiros maiores que zero; um tamanho digitado duas vezes é usado uma vez.
    *   -   **Métricas a exibir**
        -   Os índices mostrados na tabela e nos gráficos de resultados: MedAE, R², RMSE e wRMSE. Os quatro são sempre calculados e salvos nos arquivos; esta opção só define o que os resultados mostram.
        -   Os quatro. Pelo menos um.
    *   -   **Recalcular a taxa de desmatamento**
        -   Quando ativado, a tabela de taxas de desmatamento de cada mapa é calculada de novo a partir da referência. Quando desativado, uma tabela já calculada para o mesmo mapa e a mesma referência por uma execução anterior é reutilizada, o que economiza tempo em uma área grande.
        -   Ativado.

Quando a referência é um alvo de desmatamento predefinido e a sua camada de floresta não está no projeto, uma linha abaixo de **Floresta no início do período** indica a camada e o ano a adicionar e harmonizar em `Variáveis <risk-variables_>`_ ("Este alvo se compara com … (…) como floresta no início do período: adicione-a e processe-a em Variáveis para avaliar."). A avaliação ainda pode ser executada com outra camada de floresta, mas a floresta contada não corresponderia à referência.

.. tip::

    Uma célula de 300 pixels em uma grade de 30 m tem 9 km de lado, ou 8100 ha. Células pequenas exigem que o mapa localize o desmatamento com precisão; células grandes exigem apenas que ele acerte o padrão geral. Compare os mapas com o mesmo tamanho de célula.

.. _risk-evaluation-method:

O que é calculado
^^^^^^^^^^^^^^^^^

Para cada mapa, a execução passa por estas fases:

1.  *Taxas por classe.* Os pixels do mapa são agrupados por valor (a sua classe de risco). Para cada classe, o aplicativo conta os pixels que eram floresta no início do período e os desmatados na referência. Cada classe recebe uma taxa relativa que cresce linearmente com o seu valor, de 0 para o valor 1 até 1 para o valor 65535. Todas as taxas são então multiplicadas por um único fator de correção, de modo que, aplicadas à floresta de cada classe, reproduzam o desmatamento total observado. O mapa, portanto, decide apenas *onde* o desmatamento é predito, nunca *quanto*.
2.  *Predito e observado por célula.* A área é dividida em células quadradas do tamanho escolhido (as células da última linha e da última coluna podem ser menores). Em cada célula, o desmatamento predito é a soma, sobre os seus pixels, da taxa corrigida da classe de cada um multiplicada pela área do pixel; o desmatamento observado é a área perdida na referência. Ambos estão em hectares, para o período inteiro. As células sem floresta no início do período ficam de fora.
3.  *Índices.* Os valores preditos e observados das células restantes são comparados com os quatro índices abaixo, cada um arredondado para duas casas decimais.

.. list-table::
    :header-rows: 1
    :widths: 14 46 40

    *   -   Índice
        -   Definição
        -   Como interpretar
    *   -   MedAE
        -   Erro absoluto mediano: a mediana, sobre as células, da diferença absoluta entre o desmatamento predito e o observado, em hectares.
        -   O erro de uma célula típica. Quanto menor, melhor. Ignora as poucas células com erros muito grandes.
    *   -   R²
        -   O quadrado do coeficiente de correlação entre o desmatamento predito e o observado nas células. Sem unidade, de 0 a 1.
        -   A parcela da variação entre células que o mapa acompanha. Quanto maior, melhor. Favorece um mapa que ordena bem as células, mesmo quando os seus valores são altos ou baixos demais.
    *   -   RMSE
        -   Raiz do erro quadrático médio: a raiz quadrada da média das diferenças ao quadrado, em hectares.
        -   Quanto menor, melhor. Os erros grandes pesam muito mais do que no MedAE, de modo que alguns focos mal preditos o elevam.
    *   -   wRMSE
        -   O mesmo, com cada célula ponderada pela sua parcela da floresta no início do período.
        -   Quanto menor, melhor. As células com pouca floresta (na borda da área, ou quase totalmente desmatadas) contam menos.

Por causa da correção da fase 1, o total predito sobre a floresta é igual ao total observado para todos os mapas. Uma diferença nos índices entre dois mapas é, portanto, uma diferença em onde eles localizam o desmatamento. Compare os índices apenas entre linhas com o mesmo tamanho de célula: os erros em hectares crescem com o tamanho das células.

.. note::

    As taxas da fase 1 são calculadas da mesma forma para todos os tipos de mapa, incluindo os mapas de referência (JNR) e os rasters importados: o valor do pixel é lido como um risco relativo. Um mapa cujos valores mais altos não significam um risco mais alto obtém resultados ruins.

Um mapa que não pode ser avaliado (por exemplo, porque o seu raster não está mais no disco) fica fora dos resultados sem interromper a execução: verifique se a tabela tem uma linha para cada mapa que você escolheu.

.. _risk-evaluation-results:

Ler os resultados
^^^^^^^^^^^^^^^^^

Selecione **Detalhes** em uma linha "pronto". Os resultados abrem em um diálogo largo, cujo título é o nome da referência, com três abas: **Tabela**, **Gráficos** e **Pred. vs obs.** Selecione **Fechar** para sair dele. Uma execução em que nenhum mapa pôde ser avaliado mostra "Nenhum índice armazenado para esta execução."

Tabela
""""""

.. shot: evaluation-table | The results dialog of the demo evaluation on the Table tab: one line per map and cell size (nine maps, cell sizes 50 and 100, 18 lines) with the columns prediction, model, period, truth, csize_coarse_grid, csize_coarse_grid_ha, ncell, MedAE, R2, RMSE, wRMSE. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/evaluation-table.png
    :alt: A aba Tabela dos resultados da avaliação

A tabela tem uma linha por mapa e por tamanho de célula, ordenada por tamanho de célula, depois por conjunto de dados e depois por modelo.

.. list-table::
    :header-rows: 1
    :widths: 28 72

    *   -   Coluna
        -   Conteúdo
    *   -   ``prediction``
        -   O identificador do mapa: o modelo, o conjunto de dados, ``y`` com o ano do conjunto de dados do próprio modelo e, para um mapa de janela móvel, a janela (por exemplo ``glm_v1__validation_y2001`` para um mapa do conjunto de dados ``validation`` feito por um modelo treinado com dados de 2001). A coluna ``model`` traz o nome completo da predição.
    *   -   ``model``
        -   O rótulo do mapa: o tipo de modelo (GLM, RF, ICAR, MW com a sua janela, JNR) seguido do nome da predição.
    *   -   ``period``
        -   O conjunto de dados sobre o qual o mapa foi calculado ("imported" para um raster importado).
    *   -   ``truth``
        -   A camada de referência da execução.
    *   -   ``csize_coarse_grid``, ``csize_coarse_grid_ha``
        -   O lado das células em pixels e a área de uma célula completa em hectares.
    *   -   ``ncell``
        -   O número de células comparadas (as que têm floresta no início do período).
    *   -   ``MedAE``, ``R2``, ``RMSE``, ``wRMSE``
        -   Os índices escolhidos em **Métricas a exibir**.

Gráficos
""""""""

.. shot: evaluation-charts | The results dialog of the demo evaluation on the Charts tab: four bar charts, two per row, titled "MedAE (ha) ↓", "R² ↑", "RMSE (ha) ↓" and "wRMSE (ha) ↓", each with one group of bars per map (nine groups) and one bar per cell size (legend "csize 50 px", "csize 100 px"). Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/evaluation-charts.png
    :alt: A aba Gráficos comparando os mapas em cada índice

A aba **Gráficos** compara os mapas, com um gráfico de barras por índice exibido, dois por linha: "MedAE (ha) ↓", "R² ↑", "RMSE (ha) ↓" e "wRMSE (ha) ↓". A seta indica o sentido de um resultado melhor: para baixo nos erros, para cima no R².

Em cada gráfico, o eixo horizontal lista os mapas (o rótulo do mapa e depois o seu conjunto de dados) e cada mapa tem uma barra por tamanho de célula, em tons que vão do claro ao escuro à medida que as células crescem. Com vários tamanhos de célula, uma legenda os identifica ("csize 300 px"); selecione um item para ocultar ou mostrar as suas barras. Passe o cursor sobre uma barra para ler o mapa, o valor e o tamanho de célula.

Predito versus observado
""""""""""""""""""""""""

.. shot: evaluation-pred-obs | The results dialog of the demo evaluation on the "Pred. vs obs." tab with Cell size (pixels) = 50: the cards of the nine maps side by side, each with the model chip, the prediction name, the "dataset · target" line, the scatter titled "Grid cells of … ha" with the red dashed line and the "MedAE = … ha / R2 = … / n = 588" block, and the Download plot link; the tooltip of one point open. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/evaluation-pred-obs.png
    :alt: Os gráficos de predito versus observado dos nove mapas

A aba **Pred. vs obs.** mostra um cartão por mapa, lado a lado, para um tamanho de célula. Quando a execução tem vários tamanhos de célula, escolha um em **Tamanho da célula (pixels)**; a aba abre no menor.

Cada cartão traz no cabeçalho o tipo de modelo, o nome da predição e, abaixo deles, o seu conjunto de dados e o alvo desse conjunto de dados. O gráfico tem um ponto por célula da grade:

-   O eixo horizontal é o desmatamento observado da célula e o eixo vertical, o predito, ambos em hectares e na mesma faixa.
-   A linha tracejada vermelha é a linha de concordância perfeita. Um ponto acima dela é uma célula em que o mapa prediz mais desmatamento do que o observado; um ponto abaixo dela, menos. Quanto mais concentrada a nuvem em torno da linha, melhor o mapa.
-   O título informa a área de uma célula ("Células de grade de … ha"), e o bloco no canto superior esquerdo repete o MedAE, o R² e o número de células (n) do mapa nesse tamanho de célula.
-   Passe o cursor sobre uma célula para ler o seu número, o seu desmatamento observado e predito, a sua área de floresta no início do período e o seu resíduo (predito menos observado), tudo em hectares.
-   Aproxime com a roda do mouse; os dois eixos são ampliados juntos, de modo que a linha mantém a sua inclinação.

Um mapa com mais de 10000 células é simplificado para exibição: a área do gráfico é dividida em uma grade fina de 200 por 200 quadrados e um ponto é mantido em cada quadrado que contenha algum. A forma da nuvem e todos os pontos isolados permanecem, e os pontos mantidos mostram os seus valores verdadeiros. Uma linha abaixo do gráfico mostra então, por exemplo, "Exibindo 8,412 de 25,300 pontos". Os índices e os arquivos sempre usam todas as células.

**Baixar gráfico**, abaixo de cada cartão, salva o gráfico como uma imagem PNG, com todos os pontos, o título, a linha 1:1 e os índices: use-a em relatórios.

Arquivos de saída
^^^^^^^^^^^^^^^^^

Cada execução grava os seus arquivos em uma pasta própria dentro da pasta do projeto: ``evaluation``, depois uma pasta com o nome da referência e, por fim, uma pasta com o nome da execução.

.. list-table::
    :header-rows: 1
    :widths: 42 58

    *   -   Arquivo
        -   Conteúdo
    *   -   ``indices_all.csv``
        -   A tabela de resultados: uma linha por mapa e tamanho de célula, com os quatro índices.
    *   -   ``defrate_cat_<map>_<dataset>.csv``
        -   A tabela de taxas de desmatamento de um mapa em relação à referência, com as colunas descritas em `O que uma execução grava <risk-inference-output_>`_.
    *   -   ``pred_obs_<map>_<dataset>_<cell size>.csv``
        -   Uma linha por célula: ``cell``, ``nfor_obs`` e ``ndefor_obs`` (pixels de floresta no início e de desmatamento), ``nfor_obs_ha``, ``ndefor_obs_ha`` e ``ndefor_pred_ha`` (os mesmos valores e a predição, em hectares).
    *   -   ``pred_obs_<map>_<dataset>_<cell size>.png``
        -   O gráfico de predito versus observado.
    *   -   ``indices_<map>_<dataset>_<cell size>.csv``
        -   Os índices de um mapa em um tamanho de célula.

Aqui, ``<map>`` é o rótulo da coluna ``model``. A execução mais recente sobre uma referência também copia os seus arquivos para a pasta da referência, um nível acima.

.. _risk-evaluation-delete:

Excluir uma avaliação
^^^^^^^^^^^^^^^^^^^^^

Selecione **Excluir** na linha e confirme no diálogo **Excluir avaliação?**. A execução é removida do projeto e a sua pasta própria é excluída. As cópias na pasta da referência permanecem. As predições não são alteradas. Esta ação não pode ser desfeita.

Mensagens comuns
^^^^^^^^^^^^^^^^

"Nenhuma variável harmonizada ainda — conclua primeiro as etapas anteriores."
    O projeto não tem nenhuma camada harmonizada para usar como referência. Adicione e harmonize o desmatamento observado e a cobertura florestal do período de validação em `Variáveis <risk-variables_>`_ e `Harmonização <risk-harmonization_>`_.

"Nenhuma predição disponível ainda — execute primeiro a inferência."
    **Nova avaliação** fica desativado porque o projeto não tem mais nenhuma predição. Crie uma em `Inferência <risk-inference_>`_.

"Select a truth (deforestation) variable." ou "Select a forest-at-start variable."
    Preencha **Referência — desmatamento observado** e **Floresta no início do período**.

"The forest-at-start layer must be a forest map, not the truth layer itself."
    A mesma camada foi escolhida nos dois campos. Escolha a cobertura florestal no início do período em **Floresta no início do período**.

"The interval (years) could not be read from the truth variable's name: enter the number of years it covers."
    O nome da referência não contém dois anos. Digite a duração do período em **Intervalo (anos)**.

"Interval (years) must be a whole number." ou "Interval (years) must be a positive number."
    Digite o número de anos como um número inteiro maior que zero.

"Enter at least one cell size (pixels).", "Cell size(s) must be whole numbers." ou "Cell size(s) must be positive."
    Digite os tamanhos de célula como números inteiros maiores que zero, separados por vírgulas ou espaços, por exemplo ``100, 300, 1000``.

"Selecione pelo menos uma métrica para exibir."
    Mantenha pelo menos um chip em **Métricas a exibir**.

"Selected variable no longer exists in the project."
    Uma camada escolhida no formulário foi removida enquanto o diálogo estava aberto. Feche o diálogo e comece de novo.

"Nenhum índice armazenado para esta execução."
    Nenhum dos mapas pôde ser avaliado. Verifique se os rasters das predições ainda existem (mostre-os no mapa em `Inferência <risk-inference_>`_) e se as camadas de referência e de floresta são as corretas, e execute a avaliação de novo.

"Gráfico interativo indisponível — exibindo a imagem salva."
    A tabela de células por trás de um gráfico não está mais no disco, por isso o cartão mostra o PNG salvo. Execute a avaliação de novo para recuperar o gráfico interativo.

"Arquivo de figura não encontrado: …"
    Nem a tabela de células nem a imagem desse mapa estão no disco, por exemplo porque os arquivos foram movidos ou excluídos manualmente. Execute a avaliação de novo.

.. _risk-tools:

Ferramentas
-----------

O painel **Ferramentas** reúne as ferramentas que ficam fora do fluxo de trabalho principal. Elas trabalham sobre os resultados das etapas do fluxo de trabalho e não os alteram. Por enquanto, o painel tem uma ferramenta, **Alocação de desmatamento**.

Para abrir o painel, selecione **Ferramentas** no lado esquerdo da janela do aplicativo (consulte `A janela do aplicativo <risk-window_>`_). O painel abre como um diálogo sobre o mapa:

-   no lado esquerdo, uma coluna estreita tem um ícone por ferramenta. Passe o cursor sobre um ícone para ver o nome da ferramenta e selecione-o para abri-la;
-   no topo, o nome da ferramenta, uma descrição de uma linha e um botão de informação que abre um resumo do método e das suas referências; e
-   abaixo, a ferramenta em si.

O painel nunca fica bloqueado, mas uma ferramenta precisa dos resultados sobre os quais trabalha: **Alocação de desmatamento** precisa de pelo menos uma predição.

.. shot: tools-panel | The Tools dialog of the demo project with the Deforestation allocation tool: the icon column on the left, the title with its information button and description, the New allocation button and the list with its one run, allocation_1, "ready", with its map icon. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/tools-panel.png
    :alt: O diálogo Ferramentas com a ferramenta Alocação de desmatamento e duas execuções de alocação

.. _risk-allocation:

Alocação de desmatamento
^^^^^^^^^^^^^^^^^^^^^^^^

Um mapa de risco ordena os pixels de floresta de uma jurisdição, mas não diz quantos hectares se espera que uma determinada área perca. **Alocação de desmatamento** responde a essa pergunta para uma *área de projeto* dentro da jurisdição: ela toma o desmatamento esperado em toda a jurisdição ao longo de um período de previsão e o distribui entre os pixels de acordo com a sua classe de risco. A soma sobre os pixels da área de projeto é o desmatamento alocado ao projeto.

Cada *execução de alocação* precisa de:

-   um mapa de risco: uma das predições do projeto (consulte `Inferência <risk-inference_>`_);
-   a *tabela de taxas de desmatamento* desse mapa de risco: uma linha por classe de risco, com o número de pixels de floresta e a taxa de desmatamento da classe;
-   os limites da área de projeto;
-   o desmatamento esperado na jurisdição, em hectares; e
-   a duração do período de previsão, em anos.

Uma execução devolve dois valores, o desmatamento anual e o do período inteiro da área de projeto, e, opcionalmente, um mapa da densidade de desmatamento.

A ferramenta segue a etapa de alocação do plugin deforisk para QGIS (consulte `Método e contexto <risk-background_>`_).

A lista de execuções
""""""""""""""""""""

Abaixo de **Nova alocação**, a lista **Alocação de desmatamento** mostra as execuções salvas do projeto e as execuções em andamento. Enquanto o projeto não tem nenhuma, a lista mostra "Ainda não há execuções de alocação."

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   Coluna
        -   Descrição
    *   -   **Nome da execução**
        -   O nome da execução. A linha abaixo informa a predição usada (modelo, execução e conjunto de dados), o período de previsão, a data da execução e o desmatamento alocado ao longo do período inteiro (por exemplo "GLM · glm_v1 — calibration · 4 anos · 2026-11-26 · 1,249.6 ha").
    *   -   **Anual**
        -   O desmatamento alocado à área de projeto por ano (por exemplo "312.4 ha/ano"). Uma execução em andamento mostra um travessão.
    *   -   **Status**
        -   "pronto" para uma execução salva, "em execução" enquanto a execução é calculada e "falhou" quando ela parou por causa de um erro.

Os ícones no lado direito de uma linha dependem do seu estado. Passe o cursor sobre um ícone para ver o seu nome.

.. list-table::
    :header-rows: 1
    :widths: 22 18 60

    *   -   Ação
        -   Aparece em
        -   O que faz
    *   -   **Mostrar no mapa** / **Remover do mapa**
        -   Uma execução salva que gravou um mapa de densidade
        -   Adiciona o mapa de densidade da execução ao mapa, ou o remove. O ícone vira uma ampulheta enquanto a camada é preparada.
    *   -   **Detalhes**
        -   Uma execução salva
        -   Abre as entradas e os resultados da execução (consulte `O diálogo Detalhes <risk-allocation-details_>`_).
    *   -   **Excluir**
        -   Uma execução salva
        -   Exclui a execução e os seus arquivos (consulte `Excluir uma execução <risk-allocation-delete_>`_).
    *   -   **Editar**
        -   Uma execução que falhou
        -   Abre o formulário de novo com os valores da execução que falhou, para corrigi-los e executar novamente.
    *   -   **Dispensar**
        -   Uma execução que falhou
        -   Remove da lista a linha que falhou. Nada é excluído: uma execução que falhou não tem arquivos.

Uma execução que falhou mostra o erro em vermelho abaixo da linha. Selecione "detalhes" no fim da linha para ler a mensagem inteira. Uma execução salva também pode mostrar uma linha em vermelho: é um aviso sobre o resultado (consulte `Mensagens comuns <risk-allocation-messages_>`_).

O mapa de densidade é desenhado do verde (densidade mais baixa) ao vermelho (densidade mais alta), passando pelo amarelo, esticado entre o valor mais baixo e o mais alto do mapa. A sua legenda, **Densidade de desmatamento (ha/pixel/ano)**, mostra esses dois valores.

.. note::

    As linhas de execuções que falharam são mantidas apenas durante a sessão. Elas desaparecem quando outro projeto é aberto ou quando o aplicativo é reiniciado.

.. _risk-allocation-create:

Criar uma execução de alocação
""""""""""""""""""""""""""""""

.. shot: tools-allocation-form | The Deforestation allocation form of the demo project, filled in: Run name "allocation_1", Risk map = "RF · rf_v1__validation__forest_tmf_2010 — validation", Deforestation-rate table = "Automatic — resolved from the prediction" with the hint "No saved table. Computed on run from the forest layer below and the period's deforestation map.", Forest at period start (rate table) = forest_tmf_2010, Project borders = District with Martinique, La Trinite and Gros-Morne selected and the hint "Boundary 116079 will be downloaded when the run starts.", Forest mask = forest_tmf_2020, Expected jurisdictional deforestation (ha) = 4000, Forecast period (years) = 10, Deforestation-density map = "Project borders only". Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/tools-allocation-form.png
    :alt: O formulário de Alocação de desmatamento com todos os campos preenchidos

Para criar uma execução:

1.  Selecione **Nova alocação**.
2.  Confira o **Nome da execução**.
3.  Selecione o **Mapa de risco**.
4.  Confira a linha abaixo de **Tabela de taxas de desmatamento**: ela indica a tabela que a execução vai usar. Quando a tabela precisa ser calculada, selecione a camada **Floresta no início do período (tabela de taxas)**.
5.  Selecione os **Limites do projeto**.
6.  Opcionalmente, selecione uma **Máscara de floresta**.
7.  Informe o **Desmatamento jurisdicional esperado (ha)** e o **Período de previsão (anos)**.
8.  Opcionalmente, escolha um **Mapa de densidade de desmatamento**.
9.  Selecione **Adicionar**.

O formulário é verificado quando **Adicionar** é selecionado. Quando um valor está faltando ou errado, uma mensagem em vermelho na parte inferior do formulário indica qual, e a execução não começa. Caso contrário, o diálogo se fecha, a execução aparece na lista como "em execução" e uma notificação de tarefa mostra "Alocando o desmatamento de (nome da execução)". Quando a execução termina, a sua linha passa a "pronto" e mostra os seus valores.

**Cancelar** fecha o formulário sem executar.

.. list-table::
    :header-rows: 1
    :widths: 28 72

    *   -   Opção
        -   O que faz
    *   -   **Nome da execução**
        -   O nome da execução na lista. O formulário sugere ``allocation_1``, ``allocation_2`` e assim por diante. Obrigatório. Duas execuções salvas podem ter o mesmo nome: uma execução nunca substitui outra. Apenas o nome de uma execução que ainda está "em execução" é recusado.
    *   -   **Mapa de risco**
        -   A predição com a qual alocar. A lista contém todas as predições do projeto, mostradas como modelo, execução e conjunto de dados, incluindo os mapas de risco importados com **Importar predição** na etapa `Inferência <risk-inference_>`_. Obrigatório. Enquanto o projeto não tem nenhuma predição, o formulário mostra "Ainda não há previsões neste projeto — execute a inferência primeiro (mapas de risco externos são importados lá)."
    *   -   **Tabela de taxas de desmatamento**
        -   De onde vem a tabela de taxas: **Automática — resolvida a partir da predição** (o padrão) ou **Arquivo de tabela personalizado…** (consulte `A tabela de taxas de desmatamento <risk-allocation-table_>`_). O ícone de informação dentro do campo explica as opções.
    *   -   **Usar outra tabela…**
        -   Aparece apenas com **Arquivo de tabela personalizado…**. Seleciona um arquivo .csv na sua pasta do SEPAL. Obrigatório nesse caso.
    *   -   **Floresta no início do período (tabela de taxas)**
        -   Aparece apenas quando a tabela será calculada pela execução. Um dos rasters harmonizados ou derivados do projeto: a cobertura florestal no início do período do conjunto de dados da predição. Obrigatório nesse caso. O formulário o preenche com, nesta ordem: a **Camada de máscara** com que a predição foi feita, a variável de floresta de um modelo de referência (JNR) ou de janela móvel, ou a primeira camada de floresta de Hansen entre as variáveis explicativas do conjunto de dados. Enquanto está vazio, a dica mostra "Escolha uma camada para calcular a tabela de taxas."
    *   -   **Limites do projeto**
        -   Como a área de projeto é informada (veja a próxima tabela). O padrão é **Arquivo vetorial**. Obrigatório. A linha abaixo do campo indica o que a execução vai usar, ou mostra "Nada selecionado ainda — a execução precisa de uma área de projeto."
    *   -   **Máscara de floresta**
        -   Opcional. Um dos rasters harmonizados ou derivados do projeto. Apenas os pixels em que esse raster é igual a 1 recebem desmatamento. Deixe o campo vazio quando o mapa de risco já cobre apenas floresta, como diz a dica: "O mapa de risco já está mascarado pela floresta". Quando o projeto não tem nenhum raster desse tipo, o campo é substituído por "Este projeto ainda não tem variáveis raster processadas."
    *   -   **Desmatamento jurisdicional esperado (ha)**
        -   O desmatamento esperado em toda a área coberta pelo mapa de risco durante todo o período de previsão, em hectares. Obrigatório, zero ou mais. O aplicativo não estima esse valor: ele vem da sua linha de base jurisdicional.
    *   -   **Período de previsão (anos)**
        -   A duração do período de previsão. O padrão é 4. Deve ser maior que zero e pode ter casas decimais.
    *   -   **Mapa de densidade de desmatamento**
        -   **Não gerar** (o padrão) não grava nenhum mapa. **Apenas os limites do projeto** grava o mapa de densidade sobre a área de projeto. **Toda a área de interesse** o grava sobre todo o mapa de risco, o que gera um arquivo grande para uma área grande em resolução fina.

Os limites do projeto podem ser informados de cinco maneiras:

.. list-table::
    :header-rows: 1
    :widths: 22 78

    *   -   **Limites do projeto**
        -   O que selecionar
    *   -   **País**
        -   Um país. O seu limite é baixado quando a execução começa, e a dica mostra "O limite (código) será baixado quando a execução começar."
    *   -   **Região**
        -   Um país e, depois, uma unidade administrativa de primeiro nível.
    *   -   **Distrito**
        -   Um país, uma unidade de primeiro nível e, depois, uma unidade de segundo nível.
    *   -   **Arquivo vetorial**
        -   Um arquivo na sua pasta do SEPAL, selecionado em **Arquivo vetorial de limites**: .gpkg, .shp, .geojson ou .json.
    *   -   **Recurso do Earth Engine**
        -   Um recurso (asset) de tabela do Google Earth Engine (GEE). O recurso inteiro é usado, ou apenas as feições que têm um determinado valor em uma coluna: nesse caso, tanto a coluna quanto o valor são obrigatórios. O recurso é baixado quando a execução começa.

Seja qual for o método, os limites devem ser polígonos com um sistema de referência de coordenadas (CRS) e devem se sobrepor ao mapa de risco. Eles podem estar em qualquer CRS: a execução os reprojeta para o mapa de risco. Mudar o método apaga o que foi selecionado com o anterior.

.. important::

    O mapa de risco deve estar em um CRS projetado em metros, porque os pixels são convertidos em hectares. Um mapa de risco em graus é recusado. A grade do projeto é definida na etapa `Harmonização <risk-harmonization_>`_.

.. _risk-allocation-table:

A tabela de taxas de desmatamento
"""""""""""""""""""""""""""""""""

A tabela de taxas é um arquivo de valores separados por vírgulas (CSV) com uma linha por classe de risco. A alocação lê quatro colunas:

::

    cat         risk class, a whole number above zero, one row per class
    nfor        number of forest pixels of the class at the start of the period
    rate_mod    relative deforestation rate of the class
    pixel_area  area of one pixel in hectares, the same on every row

As tabelas gravadas pelo aplicativo têm mais colunas (``ndefor``, ``rate_obs``, ``rate_abs``, ``time_interval`` e ``defor_dens``), que a alocação não lê.

Com **Automática — resolvida a partir da predição**, o aplicativo procura a tabela nesta ordem e usa a primeira que encontra:

1.  para um mapa de risco importado, a tabela da execução mais recente da etapa `Avaliação <risk-evaluation_>`_ que o incluiu;
2.  a tabela salva com a predição, para uma predição de referência (JNR) ou de janela móvel;
3.  a tabela ao lado do raster de uma predição de janela móvel;
4.  para os outros modelos, a tabela calculada por uma execução de alocação anterior sobre a mesma predição; e
5.  caso contrário, a tabela é calculada quando a execução começa.

A linha abaixo do campo mostra o resultado assim que um mapa de risco é selecionado:

.. list-table::
    :header-rows: 1
    :widths: 40 60

    *   -   Abaixo do campo
        -   Significado
    *   -   **tabela da execução do modelo** e um nome de arquivo
        -   A tabela salva com uma predição de referência (JNR) ou de janela móvel. Para uma predição de referência (JNR), um aviso acrescenta: "This table's rates are the deforestation observed in the prediction's own period (the app applies the JNR benchmark without a model-period rate table). Override it if you have a calibration/historical table."
    *   -   **tabela ao lado do raster** e um nome de arquivo
        -   A tabela encontrada ao lado de um raster de janela móvel.
    *   -   **tabela da avaliação** e um nome de arquivo
        -   A tabela de um mapa de risco importado. Uma linha abaixo indica a avaliação de onde ela vem: "Rates from the evaluation against (truth) (date)."
    *   -   **tabela escolhida por você** e um nome de arquivo
        -   O arquivo selecionado com **Arquivo de tabela personalizado…**.
    *   -   Apenas um nome de arquivo
        -   Uma tabela calculada por uma execução anterior, reutilizada.
    *   -   "Nenhuma tabela salva. Calculada na execução a partir da camada de floresta abaixo e do mapa de desmatamento do período."
        -   A execução calcula a tabela. O campo **Floresta no início do período (tabela de taxas)** aparece.
    *   -   Apenas um aviso
        -   Nenhuma tabela pode ser encontrada nem calculada. O aviso indica o motivo (consulte `Mensagens comuns <risk-allocation-messages_>`_).

Uma tabela calculada é construída a partir de três rasters: o mapa de risco, o alvo do conjunto de dados da predição (o desmatamento do período) e a camada de floresta no início do período. A duração do período é lida no nome do alvo, que deve conter dois anos de quatro dígitos (por exemplo ``loss_forest_tmf_2001_2010``). A tabela é salva ao lado do raster da predição como ``defrate_cat_<model>_<dataset>.csv``, e as execuções posteriores sobre a mesma predição a reutilizam.

Use **Arquivo de tabela personalizado…** para alocar com uma tabela de outra execução ou de outra ferramenta, por exemplo uma tabela do período de calibração para um mapa de referência (JNR). A tabela deve pertencer ao mapa de risco: mesmas classes e mesmo tamanho de pixel.

.. _risk-allocation-compute:

Como os valores são calculados
""""""""""""""""""""""""""""""

A execução passa por estas fases:

1.  Os limites são reprojetados para o mapa de risco e o mapa de risco é recortado por eles. Um pixel tocado pelos limites é mantido.
2.  Os pixels da área de projeto são contados por classe de risco. Os pixels com o valor 0 (sem dados) ficam de fora. Com uma **Máscara de floresta**, os pixels em que a máscara não é 1 também ficam de fora.
3.  As taxas da tabela são escalonadas para que, sobre todos os pixels de floresta da tabela, somem o desmatamento jurisdicional esperado. Isso dá a cada classe uma *densidade de desmatamento*: os hectares que se espera que um pixel dessa classe perca por ano.
4.  O valor anual é a soma, sobre as classes, do número de pixels do projeto multiplicado pela densidade da classe. O valor do período inteiro é o valor anual multiplicado pelo período de previsão.

Sendo D o desmatamento jurisdicional esperado (ha), Y o período de previsão (anos), A a área de pixel da tabela (ha) e i uma classe de risco:

::

    rho           = D / (A * sum_i(nfor_i * rate_mod_i))
    rate_abs_i    = rate_mod_i * rho
    defor_dens_i  = rate_abs_i * A / Y            (ha per pixel per year)

    annual  (ha/yr) = sum_i(count_i * defor_dens_i)
    entire  (ha)    = annual * Y

em que ``count_i`` é o número de pixels do projeto da classe i. Uma classe da área de projeto que não está na tabela recebe densidade zero, e a execução a informa como um aviso.

Quando o aplicativo calcula a tabela, as colunas vêm das contagens por classe ao longo do período de T anos:

::

    nfor_i      = pixels of class i that are forest at the start of the period
    ndefor_i    = pixels of class i deforested during the period
    rate_obs_i  = 1 - (1 - ndefor_i / nfor_i) ^ (1 / T)
    rate_mod_i  = ((i - 2) * 999999 / 65533 + 1) * 0.000001    (0 for class 1)

Um pixel conta como floresta no início quando vale 1 na camada de floresta ou 1 na camada de desmatamento. ``rate_mod`` sobe em linha reta de 0.000001 para a classe 2 até 1 para a classe 65535. Na tabela de uma predição de referência (JNR), ``rate_mod`` é a parcela dos pixels de floresta da classe desmatada no período, ``ndefor / nfor``.

O mapa de densidade contém, para cada pixel, a densidade da sua classe em ha por pixel por ano. Os pixels deixados fora da contagem não têm dados (-9999).

.. _risk-allocation-details:

O diálogo Detalhes
""""""""""""""""""

.. shot: tools-allocation-details | The details dialog of the run allocation_1 of the demo project: the Inputs section (Risk map rf_v1__validation__forest_tmf_2010, Deforestation-rate table "computed from the dataset (forest at period start: forest_tmf_2010)", Project borders "District — …", Forest mask forest_tmf_2020, Expected jurisdictional deforestation (ha) 4000, Forecast period (years) 10) and the Results section (Annual 16.8 ha/yr, Entire period 168.5 ha, Output table, Created). Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/tools-allocation-details.png
    :alt: O diálogo de detalhes de uma execução de alocação com as suas entradas e resultados

Selecione **Detalhes** em uma execução salva para ler o que ela usou e o que encontrou. Nada pode ser alterado ali. **Fechar** fecha o diálogo.

.. list-table::
    :header-rows: 1
    :widths: 32 68

    *   -   Campo
        -   Conteúdo
    *   -   **Entradas**
        -
    *   -   **Mapa de risco**
        -   O nome da predição, seguido de "(predição)". Ele permanece mesmo que a predição seja excluída depois.
    *   -   **Tabela de taxas de desmatamento**
        -   De onde veio a tabela: **tabela da execução do modelo**, **tabela ao lado do raster**, **tabela da avaliação**, **tabela escolhida por você** (com o nome do arquivo) ou **calculada a partir do conjunto de dados** (com a camada de floresta usada, quando essa execução calculou a tabela).
    *   -   **Limites do projeto**
        -   O método (**País**, **Região**, **Distrito**, **Arquivo vetorial** ou **Recurso do Earth Engine**) e o que foi selecionado: o código da unidade administrativa, o nome do arquivo ou o recurso.
    *   -   **Máscara de floresta**
        -   O nome do arquivo da máscara, ou "O mapa de risco já está mascarado pela floresta" quando a execução não tinha nenhuma.
    *   -   **Desmatamento jurisdicional esperado (ha)**
        -   Como informado.
    *   -   **Período de previsão (anos)**
        -   Como informado.
    *   -   **Resultados**
        -
    *   -   **Anual**
        -   O desmatamento alocado à área de projeto por ano, em ha/ano.
    *   -   **Período inteiro**
        -   O valor anual multiplicado pelo período de previsão, em ha.
    *   -   **Tabela de saída**
        -   O caminho da tabela de resultados da execução.
    *   -   **Criado em**
        -   A data da execução.

Os avisos da execução, se houver, são listados em vermelho na parte inferior.

Arquivos de saída
"""""""""""""""""

Cada execução tem a sua própria pasta na pasta do projeto, ``allocation/<run name>_<run id>/``. O identificador da execução é acrescentado pelo aplicativo, de modo que duas execuções com o mesmo nome nunca compartilham uma pasta. Os caracteres do nome que não sejam letras, dígitos, hifens e sublinhados são substituídos por sublinhados.

.. list-table::
    :header-rows: 1
    :widths: 38 62

    *   -   Arquivo
        -   Conteúdo
    *   -   ``defor_project.csv``
        -   O resultado: duas linhas, anual e período inteiro.
    *   -   ``defrate_cat_forecast.csv``
        -   A tabela de taxas da execução, com ``rate_abs`` e ``defor_dens`` calculados para a previsão.
    *   -   ``project_borders.gpkg``
        -   Os limites do projeto como a execução os usou, seja qual for o método.
    *   -   ``project_borders_repro.gpkg``
        -   Os mesmos limites no CRS do mapa de risco.
    *   -   ``project_riskmap.tif``
        -   O mapa de risco recortado pelos limites do projeto.
    *   -   ``project_mask.tif``
        -   A máscara de floresta na grade do mapa de risco recortado. Gravado apenas com uma **Máscara de floresta**.
    *   -   ``deforestation_density_map.tif``
        -   O mapa de densidade, em ha por pixel por ano. Gravado apenas quando um **Mapa de densidade de desmatamento** foi solicitado.

``defor_project.csv`` tem três colunas:

::

    period,length (yr),deforestation (ha)
    annual,1,312.4
    entire,4,1249.6

Como a execução mantém a sua própria cópia dos limites, os seus resultados continuam legíveis quando o arquivo ou o recurso de onde eles vieram muda.

.. _risk-allocation-delete:

Excluir uma execução
""""""""""""""""""""

Para excluir uma execução salva:

1.  Selecione **Excluir** na sua linha.
2.  No diálogo **Excluir execução de alocação**, confirme.

A execução sai do projeto e a sua pasta é excluída, com a tabela de resultados e o mapa de densidade. Se o mapa de densidade estiver no mapa, ele é removido. Esta ação não pode ser desfeita.

A tabela de taxas calculada ao lado do raster de uma predição não é excluída com a execução: a próxima execução sobre essa predição a reutiliza.

.. _risk-allocation-messages:

Mensagens comuns
""""""""""""""""

No formulário
#############

"Give the allocation run a name."
    Informe um **Nome da execução**.

"Uma alocação chamada (nome) está em execução — aguarde terminar ou escolha outro nome."
    Uma execução com esse nome ainda não terminou. Aguarde, ou mude o **Nome da execução**.

"Choose a risk map from the project's predictions."
    Selecione um **Mapa de risco**.

"Choose the rate-table file, or switch back to automatic resolution."
    **Arquivo de tabela personalizado…** está selecionado e nenhum arquivo foi escolhido. Selecione o arquivo em **Usar outra tabela…**, ou selecione **Automática — resolvida a partir da predição**.

"The forecast period must be at least one year."
    O **Período de previsão (anos)** está vazio, é zero ou é negativo. Informe um valor maior que zero.

"Expected jurisdictional deforestation cannot be negative (hectares)."
    O **Desmatamento jurisdicional esperado (ha)** está vazio ou é negativo. Informe zero ou mais.

"Choose the project borders." / "Choose the project borders vector file." / "Choose the administrative area for the project borders." / "Choose the Earth Engine asset for the project borders."
    Os **Limites do projeto** estão incompletos: conclua a seleção do método escolhido.

"Choose a value for the (column) filter on the borders asset."
    Uma coluna do recurso está selecionada sem nenhum valor. Selecione o valor, ou use o recurso inteiro.

"The selected (rate table, mask, forest-at-start or project borders) file does not exist: (path)"
    O arquivo foi movido ou excluído. Selecione outro.

"Choose the forest layer at the start of the prediction's period: the rate table will be computed from it."
    Selecione a camada **Floresta no início do período (tabela de taxas)**.

"The rate table cannot be computed: the dataset's target (name) has no start and end year in its name (e.g. 'forest_loss_2015_2020'), so the period length is unknown. Select a rate table manually."
    A duração do período é lida no nome do alvo. Selecione **Arquivo de tabela personalizado…** e escolha uma tabela.

"No rate table for moving-window prediction (name): expected (file) beside the raster. Re-run inference or select a table manually." ou "No rate table recorded for JNR prediction (name). Re-run inference or select a table manually."
    A tabela gravada com a predição está faltando. Execute a predição de novo na etapa `Inferência <risk-inference_>`_, ou selecione **Arquivo de tabela personalizado…**.

"Evaluate this imported map first (it has no dataset to compute a rate table from), or select a rate table manually."
    Um mapa de risco importado obtém a sua tabela na etapa `Avaliação <risk-evaluation_>`_. Avalie o mapa ali, ou selecione **Arquivo de tabela personalizado…**.

Em uma execução que falhou
##########################

"Rate table is missing required column(s): …"
    A tabela precisa das colunas ``cat``, ``nfor``, ``rate_mod`` e ``pixel_area``. As outras mensagens que começam com "Rate table" indicam a coluna a corrigir: ``cat`` contém números inteiros maiores que zero, sem duplicatas; as outras colunas não contêm valores negativos nem ausentes; e ``pixel_area`` é a mesma em todas as linhas.

"Rate table denominator sum(nfor * rate_mod) is zero: the table carries no deforestation risk, so no deforestation can be allocated."
    Todas as classes da tabela têm taxa zero ou nenhuma floresta. Use outra tabela.

"Risk-map pixel area (…) does not match the rate table's pixel_area (…): the table belongs to a different raster."
    As duas áreas diferem em mais de 1 %. Use a tabela feita para esse mapa de risco.

"None of the project's risk classes appear in the rate table: the table does not belong to this risk map."
    Use a tabela feita para esse mapa de risco.

"The risk map must use a projected, metre-based CRS: allocation converts pixel counts to hectares. Reproject it (e.g. to the local UTM zone) first."
    O mapa de risco está em graus. Use uma predição feita em uma grade em metros.

"Could not crop the risk map to the project borders: they do not intersect the risk map." ou "No eligible risk-map pixels inside the project borders: the borders do not intersect the risk map (or the mask removes every pixel)."
    A área de projeto está fora do mapa de risco, ou a **Máscara de floresta** não tem nenhum pixel igual a 1 dentro dela. Verifique os limites e a máscara.

"The selected project borders contain no features." / "The selected project borders have no CRS, so they cannot be reprojected onto the risk map." / "The selected project borders have no usable geometry: every feature is null or empty." / "The selected project borders mix real geometry with (n) null or empty feature(s). Fix the source data before running."
    Corrija o arquivo ou o recurso, depois selecione **Editar** na linha que falhou e execute de novo.

"The project borders must be polygons; got (types). A points or lines layer cannot crop a risk map."
    Selecione uma camada de polígonos.

"Could not fetch the boundary for administrative area (code)." ou "The Earth Engine borders export produced no file."
    Não foi possível baixar o limite. Selecione **Editar** na linha que falhou e execute de novo.

Em uma execução salva
#####################

"(n) project pixel(s) (share) carry risk classes absent from the rate table (…); they were allocated zero deforestation."
    Algumas classes da área de projeto não estão na tabela, de modo que os valores são mais baixos do que deveriam. Verifique se a tabela pertence ao mapa de risco. Para uma predição de referência (JNR), uma classe que não tinha floresta no período da tabela não tem linha.

"Não foi possível exibir o mapa de densidade de (nome): (erro)"
    Não foi possível adicionar o mapa de densidade ao mapa nem removê-lo dele. A mensagem indica a causa.

.. _risk-background:

Método e contexto
-----------------

Este capítulo explica as ideias por trás das etapas do aplicativo. Leia-o uma vez: os capítulos das etapas fazem referência a ele.

O que é um mapa de risco de desmatamento
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Um *mapa de risco de desmatamento* dá a cada pixel de floresta de uma área um valor que ordena a sua chance de ser desmatado: quanto mais alto o valor, mais alto o risco. O mapa diz *onde* o desmatamento é mais provável, não *quanto* haverá. A quantidade vem de outro lugar: do desmatamento observado em um período passado (consulte `Validação em uma grade grosseira <risk-background-validation_>`_) ou de um valor informado pelo usuário (consulte `Alocação <risk-background-allocation_>`_).

Os mapas de risco são usados na Redução de Emissões por Desmatamento e Degradação florestal (REDD+) para distribuir o desmatamento esperado em uma jurisdição entre as áreas dentro dela. O Verified Carbon Standard (VCS) da Verra descreve esse uso em sua estrutura Jurisdictional and Nested REDD+ (JNR), na *JNR Risk Mapping Tool* e na ferramenta *VT0007 Unplanned Deforestation Allocation (UDef-A)*.

Um mapa é construído relacionando o desmatamento passado ao que pode explicá-lo: a distância até a borda da floresta, até estradas, até rios e até cidades, a altitude, a declividade, as áreas protegidas e assim por diante. Cada modelo do aplicativo aprende essa relação em um período passado e a aplica à floresta de uma data posterior. A mesma abordagem mapeia o risco de outros eventos (consulte `Eventos diferentes do desmatamento <risk-background-events_>`_).

Períodos e anos
^^^^^^^^^^^^^^^

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/periods.gif
    :alt: Três florestas em 2001, 2010 e 2020. As perdas de 2001–2010 treinam um modelo cujo mapa de risco de 2010 é confrontado com as perdas de 2010–2020. Depois, as perdas dos dois períodos treinam um modelo cujo mapa de risco de 2020 serve para a alocação

O método trabalha com três anos, t1, t2 e t3, e quatro períodos:

.. list-table::
    :header-rows: 1
    :widths: 18 18 64

    *   -   Período
        -   Anos
        -   Uso
    *   -   Calibração
        -   t1 a t2
        -   Um modelo é treinado com o desmatamento desse período.
    *   -   Validação
        -   t2 a t3
        -   O modelo treinado no período de calibração prediz o risco em t2, e o mapa é comparado com o desmatamento observado nesse período.
    *   -   Histórico
        -   t1 a t3
        -   Um modelo é treinado de novo no período inteiro, para usar todos os dados.
    *   -   Previsão
        -   a partir de t3
        -   O modelo do período histórico prediz o risco em t3. É esse mapa que é usado para alocar o desmatamento futuro.

O aplicativo não tem campos para t1, t2 e t3. Os anos são os escolhidos para as camadas, e um período é um *conjunto de dados*:

1.  Na etapa `Variáveis <risk-variables_>`_, adicione a cobertura florestal de cada um dos três anos (2001, 2010 e 2020 no projeto de demonstração). Adicione as variáveis que mudam com o tempo para os anos necessários.
2.  Na etapa `Camadas derivadas <risk-derived_>`_, construa uma camada de perda florestal por período a partir de dois anos de floresta (por exemplo ``loss_forest_tmf_2001_2010``) e as distâncias até a borda da floresta no início de cada período. As camadas de desmatamento do catálogo de variáveis dão o mesmo resultado em uma única etapa.
3.  Na etapa `Conjunto de dados <risk-dataset_>`_, crie um conjunto de dados por período: o seu alvo é a camada de perda do período, e as suas variáveis explicativas são as camadas no início do período. Um conjunto de dados feito para predizer em uma data posterior contém as mesmas variáveis explicativas nessa data.
4.  Na etapa `Treinar <risk-train_>`_, treine um modelo com o conjunto de dados do período de calibração. Na etapa `Inferência <risk-inference_>`_, aplique-o ao conjunto de dados cujas variáveis explicativas estão em t2. Na etapa `Avaliação <risk-evaluation_>`_, compare o mapa com a perda do período de validação.
5.  Treine de novo no período histórico, prediga em t3 e use esse mapa em `Alocação de desmatamento <risk-allocation_>`_.

.. note::

    A duração de um período é lida a partir dos dois anos presentes no nome da sua camada de perda. Mantenha os dois anos no nome de um alvo.

Os modelos
^^^^^^^^^^

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/models.gif
    :alt: À esquerda, o modelo de referência divide a floresta em faixas pela distância até a borda, cada uma com o dobro da largura da anterior, até um limiar, e colore cada faixa pela sua taxa de eventos. À direita, uma janela desliza sobre a floresta e colore cada pixel pela parcela de eventos ao seu redor; uma janela maior dá um mapa mais suave

O aplicativo tem cinco modelos, em dois grupos (consulte `Os modelos <risk-models_>`_ para as suas opções).

O primeiro grupo segue a abordagem de mapeamento de risco da *JNR Risk Mapping Tool*, tal como implementada no pacote Python riskmapjnr. Esses modelos usam apenas as camadas do conjunto de dados, sem amostra de pontos:

-   **Referência (JNR)** pressupõe que o risco diminui com a distância até a borda da floresta. Um limiar de distância é a distância dentro da qual ocorreu uma parcela escolhida do desmatamento do período (99,5 % por padrão). A floresta dentro do limiar é dividida em classes de distância cujos limites seguem uma série geométrica, e cada classe é dividida de novo por subjurisdição. Cada uma dessas classes recebe a taxa de desmatamento observada nela. Esse mapa é a referência com a qual os outros modelos são comparados.
-   **Janela móvel** dá a cada pixel a taxa de desmatamento observada ao seu redor, em uma janela quadrada de um tamanho escolhido. Cada tamanho de janela gera o seu próprio mapa (5, 11 e 21 pixels por padrão). Além do limiar de distância, o risco é fixado na classe mais baixa.

O segundo grupo é o dos modelos estatísticos, que seguem a abordagem do pacote Python forestatrisk: uma amostra de pontos é sorteada na etapa `Amostragem <risk-sampling_>`_, o modelo relaciona o alvo às variáveis explicativas nesses pontos, e o modelo ajustado prediz uma probabilidade de desmatamento para cada pixel:

-   **GLM (Regressão logística)** é uma regressão logística: cada variável explicativa tem um coeficiente, o que torna o modelo fácil de interpretar;
-   **Random Forest** é um conjunto de árvores de decisão, que lida com efeitos não lineares e com interações entre variáveis explicativas; e
-   **iCAR (modelo espacial bayesiano)** é uma regressão logística com um termo a mais, um efeito espacial estimado em células quadradas, que dá conta do que as variáveis explicativas não explicam em cada parte da área. É ajustado com forestatrisk e é o mais lento dos três.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/statistical.gif
    :alt: Os pontos da amostra leem a sua distância até a borda da floresta e caem num gráfico como evento ou não evento; uma curva ajustada a eles colore cada pixel de floresta pela sua distância; o Random Forest ajusta degraus em vez de uma curva; o iCAR adiciona um efeito espacial por célula quadrada, que eleva o risco onde há mais eventos do que a distância explica

Classes de risco
^^^^^^^^^^^^^^^^

Seja qual for o modelo, um mapa de risco é um raster de números inteiros de 1 a 65535, em que 0 significa sem dados:

-   um modelo estatístico prediz uma probabilidade, que é reescalada para as classes de 1 a 65535;
-   um mapa de janela móvel contém a taxa local reescalada para as classes de 2 a 65535, e a classe 1 para os pixels sem risco;
-   um mapa de referência (JNR) contém uma classe por classe de distância e subjurisdição; e
-   um mapa de risco importado é levado para a mesma escala quando é importado.

Uma classe não diz nada por si só. Ela ganha significado com a *tabela de taxas de desmatamento* do mapa, que dá para cada classe o número de pixels de floresta e uma taxa de desmatamento (consulte `A tabela de taxas de desmatamento <risk-allocation-table_>`_).

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/classes.gif
    :alt: Para cada classe de um mapa de risco, os pixels de floresta e os pixels desmatados do período são contados numa linha da tabela de taxas, e a razão entre eles dá à classe a sua taxa de desmatamento; depois, as taxas colorem o mapa, da mais baixa à mais alta

.. _risk-background-validation:

Validação em uma grade grosseira
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/validation.gif
    :alt: Uma grade grosseira sobre o mapa de risco dá a cada célula uma quantidade predita e uma observada, e cada célula vira um ponto em um gráfico de predito versus observado em torno da linha 1:1

Um mapa de risco não pode ser verificado pixel a pixel: um pixel é desmatado ou não, enquanto o mapa dá um risco. Em vez disso, a etapa `Avaliação <risk-evaluation_>`_ compara áreas:

1.  A área é dividida em células quadradas de um tamanho escolhido em pixels (300 por padrão). Vários tamanhos podem ser solicitados de uma vez.
2.  A tabela de taxas do mapa é calculada para o período de validação, de modo que o mapa prediga o mesmo desmatamento total que o observado. Cada classe passa então a ter uma densidade, em ha por pixel.
3.  Em cada célula, o desmatamento predito é a soma das densidades dos seus pixels, e o desmatamento observado é a área dos seus pixels desmatados. As células sem floresta no início do período ficam de fora.
4.  As duas séries são comparadas com quatro índices.

.. list-table::
    :header-rows: 1
    :widths: 18 82

    *   -   Índice
        -   Significado
    *   -   R²
        -   O quadrado da correlação entre o desmatamento predito e o observado. Quanto mais perto de 1, melhor.
    *   -   MedAE
        -   O erro absoluto mediano, em ha. Quanto menor, melhor.
    *   -   RMSE
        -   A raiz do erro quadrático médio, em ha. Quanto menor, melhor.
    *   -   wRMSE
        -   O RMSE com cada célula ponderada pela sua área de floresta, em ha. Quanto menor, melhor.

Como os totais são igualados antes, esses índices medem o quanto o mapa localiza bem o desmatamento, não quanto ele prediz. Compare os mapas com a mesma referência e o mesmo tamanho de célula.

.. _risk-background-allocation:

Alocação
^^^^^^^^

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/anim/allocation.gif
    :alt: Uma quantidade total é repartida entre as classes de risco em proporção à taxa vezes o número de pixels e espalhada sobre o mapa; depois, conta-se a parcela que cai dentro de um polígono de projeto

A alocação é o mesmo cálculo voltado para o futuro. As taxas da tabela são escalonadas para que somem o desmatamento esperado na jurisdição ao longo do período de previsão, que o usuário informa. Cada classe passa então a ter uma densidade em ha por pixel por ano, e o desmatamento de qualquer área dentro da jurisdição é a soma das densidades dos seus pixels (consulte `Como os valores são calculados <risk-allocation-compute_>`_). Esse é o ajuste de quantidade descrito em *VT0007 Unplanned Deforestation Allocation (UDef-A)*, usado com o módulo VMD0055.

.. _risk-background-events:

Eventos diferentes do desmatamento
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

O aplicativo mapeia o risco de qualquer evento fornecido como uma camada binária: 1 onde o evento aconteceu durante um período, 0 onde ele poderia ter acontecido e não aconteceu. O desmatamento é o evento para o qual o método foi concebido e o dos exemplos, mas o mesmo fluxo de trabalho mapeia o risco de degradação florestal, de exploração seletiva de madeira ou de fogo.

O `catálogo de variáveis <risk-variables-catalogue_>`_ oferece estes alvos além das camadas de desmatamento:

.. list-table::
    :header-rows: 1
    :widths: 18 44 38

    *   -   Evento
        -   Camada alvo
        -   Período no nome
    *   -   Degradação florestal
        -   **Degradação florestal (JRC TMF)**
        -   Sim: um **Ano inicial** e um **Ano final**.
    *   -   Exploração seletiva de madeira
        -   **Exploração seletiva de madeira (MapBiomas Brasil)**, para uma AOI dentro do Brasil
        -   Sim com **Em um período**; não com **Por ano**.
    *   -   Fogo
        -   **Área queimada (MODIS / VIIRS)**, **Área queimada (MapBiomas)** ou **Focos de fogo ativo (MODIS / VIIRS / FIRMS)** com a medida **Qualquer detecção (0/1)**
        -   Não: a camada cobre um ano ou um mês.

Uma camada própria também funciona, adicionada como um raster categórico com 1 para o evento (consulte `Adicionar a sua própria variável <risk-variables-custom_>`_). **Perda — detecção de mudanças** e **Ganho — detecção de mudanças** também criam um alvo a partir de duas máscaras de presença quaisquer da mesma coisa, por exemplo uma máscara de cobertura da terra do MapBiomas em dois anos (consulte `Camadas derivadas <risk-derived_>`_). **Histórico de fogo (MODIS)** e **Histórico de fogo (MapBiomas)** são camadas contínuas que olham para antes do período: são variáveis explicativas, não alvos.

O que se aplica a um alvo desse tipo:

-   **GLM (Regressão logística)**, **Random Forest** e **iCAR (modelo espacial bayesiano)** aprendem qualquer alvo binário a partir de quaisquer variáveis explicativas.
-   **Referência (JNR)** e **Janela móvel** são modelos de mudança florestal. Eles precisam de uma camada de floresta no início do período, da distância dela até a borda da floresta e de um alvo cujo nome contenha um ano inicial e um ano final. O aplicativo aceita um alvo de intervalo como **Degradação florestal (JRC TMF)**, com a floresta TMF do ano inicial como camada de floresta. Ele recusa um alvo de um único ano, como uma área queimada (consulte `Mensagens comuns <risk-train-messages_>`_).
-   `Avaliação <risk-evaluation_>`_ pontua um mapa de qualquer evento. Em **Floresta no início do período**, escolha uma camada 0/1 da área onde o evento poderia acontecer; para **Degradação florestal (JRC TMF)**, o aplicativo propõe a floresta TMF não perturbada do ano inicial quando o projeto a tem. **Intervalo (anos)** é lido no nome da referência apenas quando ele contém dois anos: caso contrário, digite-o. Os nomes dos campos, os gráficos e as legendas falam de desmatamento e de floresta qualquer que seja o evento, e um mapa de risco é exibido com a legenda **Risco de desmatamento**.
-   **Alocação de desmatamento** não se aplica: ela reparte uma área esperada de desmatamento entre os pixels de floresta de cada classe de risco.

Para mapear o risco de outro evento:

1.  Em `Variáveis <risk-variables_>`_, adicione o alvo de cada período (por exemplo **Área queimada (MODIS / VIIRS)** para dois anos), as variáveis explicativas tal como eram no início de cada período e uma camada 0/1 da área onde o evento pode acontecer (por exemplo uma cobertura florestal ou uma máscara de cobertura da terra).
2.  Em `Harmonização <risk-harmonization_>`_, coloque todas as camadas em uma única grade.
3.  Em `Conjunto de dados <risk-dataset_>`_, crie um conjunto de dados por período, com o evento do período como alvo.
4.  Em `Amostragem <risk-sampling_>`_, sorteie uma amostra estratificada sobre o alvo do primeiro período, mascarada pela área em risco.
5.  Em `Treinar <risk-train_>`_, treine **GLM (Regressão logística)**, **Random Forest** ou **iCAR (modelo espacial bayesiano)** com o primeiro conjunto de dados.
6.  Em `Inferência <risk-inference_>`_, aplique o modelo ao conjunto de dados do período posterior, com a área em risco como **Camada de máscara**, e pontue o mapa em `Avaliação <risk-evaluation_>`_ em relação ao evento desse período.

Para quem vem do plugin deforisk para QGIS
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Spatial Risk é o sucessor do plugin deforisk para QGIS. As etapas são as mesmas, em outros lugares:

.. list-table::
    :header-rows: 1
    :widths: 30 70

    *   -   No plugin
        -   No Spatial Risk
    *   -   Get variables
        -   `Área de interesse <risk-aoi_>`_, `Variáveis <risk-variables_>`_, `Harmonização <risk-harmonization_>`_ e `Camadas derivadas <risk-derived_>`_
    *   -   Escolha dos anos
        -   Os anos das camadas de floresta em `Variáveis <risk-variables_>`_ e, depois, um `conjunto de dados <risk-dataset_>`_ por período
    *   -   Benchmark
        -   `Treinar <risk-train_>`_ com **Referência (JNR)** e, depois, `Inferência <risk-inference_>`_
    *   -   Modelos FAR: amostrar as observações
        -   `Amostragem <risk-sampling_>`_
    *   -   Modelos FAR: ajustar o modelo
        -   `Treinar <risk-train_>`_ com **GLM (Regressão logística)**, **Random Forest** ou **iCAR (modelo espacial bayesiano)**
    *   -   Modelos FAR: predizer
        -   `Inferência <risk-inference_>`_
    *   -   Modelos MW
        -   `Treinar <risk-train_>`_ com **Janela móvel** e, depois, `Inferência <risk-inference_>`_
    *   -   Validação
        -   `Avaliação <risk-evaluation_>`_
    *   -   Alocação (um quadro da aba de validação)
        -   `Ferramentas <risk-tools_>`_, **Alocação de desmatamento**

O que muda:

-   Os dados vêm do GEE por meio do SEPAL, e o aplicativo é executado na sua sessão do SEPAL.
-   As variáveis vêm de um catálogo de camadas predefinidas, cada uma com as suas próprias opções, e dos seus próprios dados: um raster local, um arquivo vetorial local ou um recurso de imagem do GEE. Além de cobertura florestal, altitude, declividade, áreas protegidas, rios, estradas, cidades e subjurisdições, o catálogo tem camadas de clima, fogo, água superficial e cobertura da terra.
-   O alvo pode ser outro evento além do desmatamento, como a degradação florestal ou o fogo (consulte `Eventos diferentes do desmatamento <risk-background-events_>`_).
-   Os três anos não são definidos uma única vez para o projeto. Um projeto pode conter vários conjuntos de dados, desenhos amostrais, modelos, predições e avaliações, de modo que períodos e modelos podem ser comparados lado a lado.
-   A regressão logística e o random forest são ajustados com a biblioteca scikit-learn. O modelo iCAR é ajustado com forestatrisk.
-   Um mapa de risco feito fora do aplicativo pode ser importado na etapa `Inferência <risk-inference_>`_ e depois avaliado e usado para alocação como os demais.
-   Uma avaliação compara vários mapas com uma referência escolhida pelo usuário, de modo que mapas de conjuntos de dados diferentes são comparados em condições iguais.
-   Alguns valores padrão são diferentes. Os tamanhos de janela móvel são 5, 11 e 21 pixels, a célula da grade de validação é de 300 pixels e a célula do iCAR é de 10 km. Confira cada valor padrão com o seu próprio protocolo.
-   A tabela de taxas de uma predição de referência (JNR) contém as taxas observadas no período do próprio conjunto de dados da predição. Para alocar com as taxas de outro período, forneça essa tabela com **Arquivo de tabela personalizado…**.
-   Na alocação, os limites do projeto podem ser um limite administrativo ou um recurso do GEE, além de um arquivo vetorial, e o mapa de densidade pode ser limitado à área de projeto.

.. _risk-use-case:

Caso de uso
-----------

Este caso de uso acompanha uma analista de um programa jurisdicional de REDD+ (redução de emissões por desmatamento e degradação florestal), desde um aplicativo vazio até um mapa de risco de desmatamento validado e uma alocação para um projeto. A jurisdição é a Martinica, uma ilha das Pequenas Antilhas. Os dados de floresta são do JRC Tropical Moist Forest (TMF), lidos em três datas: 2001, 2010 e 2020. O exemplo segue o tutorial "Get started" do plugin deforisk para QGIS, para que os usuários do plugin possam comparar os resultados das duas ferramentas.

A analista:

-   calibra cinco modelos com o desmatamento de 2001 a 2010: o modelo de referência (JNR), um modelo de janela móvel e os três modelos estatísticos;
-   valida os seus mapas de risco em relação ao desmatamento de 2010 a 2020; e
-   aloca um desmatamento jurisdicional esperado a uma área de projeto com o mapa que obteve o melhor resultado.

.. note::

    Uma camada de floresta de um determinado ano é a floresta em 1º de janeiro desse ano. O período de 2001 a 2010 contém, portanto, as perdas dos anos civis de 2001 a 2009, e o período de 2010 a 2020, as de 2010 a 2019. O tutorial do plugin começa em 2000, mas a camada de floresta TMF do aplicativo começa em 2001: o período de calibração é um ano mais curto.

.. note::

    Os valores que a analista digita (nomes, limiares, hectares, anos) são exemplos. Eles mostram como o aplicativo é usado; não são uma avaliação oficial da Martinica.

    Os valores citados neste caso de uso (tamanhos, tempos, pontuações e hectares) vêm de uma execução do aplicativo em 27 de novembro de 2026. Eles vão variar um pouco quando as fontes de dados forem atualizadas.

Configurar o projeto
^^^^^^^^^^^^^^^^^^^^

1.  **Projeto**: selecione **Novo projeto**, digite ``martinique`` em **Nome do projeto** e selecione **Criar** (consulte `Projeto <risk-project_>`_).
2.  **Área de interesse**: na etapa `Área de interesse <risk-aoi_>`_, escolha o método **Country/Province**, depois Martinique, e confirme a seleção. Todas as etapas seguintes são recortadas por esse limite. A ilha é pequena, cerca de 1100 km², de modo que os downloads e as execuções de modelos são curtos.

Até que uma área seja selecionada, a etapa seguinte fica bloqueada com "Selecione primeiro uma área de interesse".

Adicionar as variáveis
^^^^^^^^^^^^^^^^^^^^^^

Na etapa `Variáveis <risk-variables_>`_, a analista adiciona dez camadas predefinidas. Para cada uma:

1.  Selecione **Nova variável**.
2.  Deixe **Origem** em **Predefinida** e escolha a camada em **Variável**.
3.  Defina os parâmetros da tabela abaixo e selecione **Adicionar**.

.. list-table::
    :header-rows: 1

    *   -   Variável
        -   Parâmetros
        -   Nome no projeto
        -   Usada para
    *   -   **Cobertura florestal (JRC TMF)**
        -   **Ano** 2001, **Definição de floresta** **Somente floresta não perturbada** (o padrão)
        -   ``forest_tmf`` (2001)
        -   Floresta no início do período de calibração
    *   -   **Cobertura florestal (JRC TMF)**
        -   **Ano** 2010, mesma definição
        -   ``forest_tmf`` (2010)
        -   Floresta no fim da calibração e no início da validação
    *   -   **Cobertura florestal (JRC TMF)**
        -   **Ano** 2020, mesma definição
        -   ``forest_tmf`` (2020)
        -   Floresta no fim do período de validação
    *   -   **Subjurisdição (FAO GAUL)**
        -   Valores padrão (distritos)
        -   ``subj``
        -   Estratificação do modelo de referência (JNR)
    *   -   **Altitude (MDE)**
        -   Valores padrão
        -   ``altitude``
        -   Preditora dos modelos estatísticos
    *   -   **Declividade (MDE)**
        -   Valores padrão
        -   ``slope``
        -   Preditora
    *   -   **Estradas (OSM / GRIP4)**
        -   Valores padrão
        -   ``roads``
        -   Origem da distância até as estradas
    *   -   **Rios (OSM)**
        -   Valores padrão
        -   ``rivers``
        -   Origem da distância até os rios
    *   -   **Cidades / áreas urbanas (JRC GHSL)**
        -   **Ano** 2010, a data entre os dois períodos; os outros parâmetros com os valores padrão
        -   ``towns`` (2010)
        -   Origem da distância até as cidades
    *   -   **Áreas protegidas (WDPA)**
        -   Valores padrão
        -   ``protected_area``
        -   Preditora

As três camadas de floresta devem ter a mesma definição de floresta: uma definição diferente do padrão faz parte do nome da variável, e os modelos procuram as camadas pelo nome.

Com **Somente floresta não perturbada**, a floresta que se torna degradada deixa de ser floresta, de modo que as camadas de perda construídas abaixo contam a degradação além do corte raso. Para contar apenas o corte raso, escolha **Floresta não perturbada + degradada** para os três anos: as camadas passam a se chamar ``forest_tmf_degraded``.

As camadas são camadas do Earth Engine, de modo que cada linha começa como uma camada a baixar. A analista seleciona **Baixar 10 pendentes** e aguarda até que cada linha tenha o seu arquivo.

Neste exemplo, os dez downloads levam cerca de um minuto.

.. shot: use-case-variables | The Variables step of the martinique project after the downloads: the source-variables list with the ten rows (forest_tmf for 2001, 2010 and 2020, subj, altitude, slope, roads, rivers, towns, protected_area), all downloaded, and forest_tmf (2010) shown on the map over Martinique with its legend. No crop.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/use-case-variables.png
    :alt: As dez variáveis de origem do projeto, baixadas, com a cobertura florestal de 2010 no mapa

.. tip::

    **Desmatamento (JRC TMF)**, na mesma lista, baixa o desmatamento de um período em uma única camada. Ao contrário da camada de perda que este caso de uso constrói a partir de duas camadas de floresta na etapa Camadas derivadas, ela não conta como perda a degradação sozinha. As camadas de floresta são necessárias nos dois casos.

Harmonizar em uma única grade
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

A etapa `Harmonização <risk-harmonization_>`_ fica bloqueada com "Adicione primeiro pelo menos uma variável" até que exista uma variável. Ela leva todas as camadas para uma única grade:

1.  Selecione a faixa **REFERÊNCIA**, que mostra "Não definida — escolha um raster e um CRS". O diálogo **Referência e projeção** se abre.
2.  Em **Raster de referência**, escolha ``forest_tmf_2001``: a camada de floresta é aquela cujo detalhe espacial mais importa.
3.  Em **EPSG**, digite ``EPSG:5490`` (RGAF09 / UTM zone 20N), a projeção do tutorial do plugin. O ícone ⌖ sugeriria ``EPSG:32620``, a zona UTM WGS 84 da Martinica, que também funciona.
4.  Mantenha o valor que o aplicativo preenche em **Resolução (m)**, o tamanho de pixel da camada TMF (30 m).
5.  Selecione **Definir referência**.
6.  Selecione **Harmonizar 10 pendentes** e aguarde até que cada linha mostre "pronto".

Neste exemplo, a grade tem 1797 por 1524 pixels (cerca de 54 por 46 km), e a harmonização das dez camadas leva menos de um minuto.

.. shot: use-case-reference | The Reference & projection dialog of the Harmonization step, filled: Reference raster forest_tmf_2001, EPSG EPSG:5490, Resolution (m) 30, the Set reference button. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/use-case-reference.png
    :alt: O raster de referência, a projeção e a resolução da grade de análise

Derivar as entradas dos modelos
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Os modelos precisam de três tipos de camadas que nenhuma fonte fornece diretamente: o desmatamento de cada período, a distância até a borda da floresta e as distâncias até as estradas, os rios e as cidades. A etapa `Camadas derivadas <risk-derived_>`_ as constrói a partir das camadas harmonizadas. Até lá, ela fica bloqueada com "Harmonize primeiro as variáveis".

Para cada linha da tabela, a analista seleciona **Nova camada derivada**, escolhe a **Operação** e as suas entradas, confere o nome que o diálogo anuncia e seleciona **Adicionar**.

.. list-table::
    :header-rows: 1

    *   -   Operação
        -   Entradas
        -   Camada criada
    *   -   **Perda — detecção de mudanças**
        -   **Camada inicial** ``forest_tmf_2001``, **Camada final** ``forest_tmf_2010``
        -   ``loss_forest_tmf_2001_2010``
    *   -   **Perda — detecção de mudanças**
        -   **Camada inicial** ``forest_tmf_2010``, **Camada final** ``forest_tmf_2020``
        -   ``loss_forest_tmf_2010_2020``
    *   -   **Borda — distância até a borda da máscara**
        -   **Variável harmonizada** ``forest_tmf_2001``
        -   ``forest_tmf_edge`` (2001)
    *   -   **Borda — distância até a borda da máscara**
        -   **Variável harmonizada** ``forest_tmf_2010``
        -   ``forest_tmf_edge`` (2010)
    *   -   **Distância — distância até a máscara**
        -   **Variável harmonizada** ``roads``
        -   ``roads_dist``
    *   -   **Distância — distância até a máscara**
        -   **Variável harmonizada** ``rivers``
        -   ``rivers_dist``
    *   -   **Distância — distância até a máscara**
        -   **Variável harmonizada** ``towns_2010``
        -   ``towns_dist`` (2010)

Cada camada é listada assim que é enviada, com o status "em execução" e depois "pronto". Várias podem ser executadas ao mesmo tempo.

Em uma camada de perda, 1 é a floresta do início que desapareceu no fim, 0 é a floresta que permaneceu, e os pixels que não eram floresta no início não têm dados. Os dois anos no nome são a forma como o modelo de referência (JNR) e o de janela móvel, e mais tarde a avaliação, conhecem a duração do período.

.. shot: use-case-derived | The Derived layers step with its seven rows ready (the two loss layers, forest_tmf_edge for 2001 and 2010, roads_dist, rivers_dist, towns_dist) and loss_forest_tmf_2001_2010 shown on the map, zoomed on a deforestation front so that stable forest and Forest loss are both visible, with the legend. No crop.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/use-case-derived.png
    :alt: As sete camadas derivadas e a perda florestal de 2001 a 2010 no mapa

Construir os dois conjuntos de dados
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Um conjunto de dados indica um alvo e as variáveis explicativas que o explicam. Na etapa `Conjunto de dados <risk-dataset_>`_, a analista cria um por período.

Calibração
""""""""""

1.  Selecione **Novo conjunto de dados**.
2.  Em **Variável alvo**, escolha ``loss_forest_tmf_2001_2010``.
3.  Em **Variáveis preditoras**, escolha ``forest_tmf (2001)``, ``forest_tmf_edge (2001)``, ``subj``, ``altitude``, ``slope``, ``roads_dist``, ``rivers_dist``, ``towns_dist`` e ``protected_area``.
4.  Digite ``calibration`` em **Nome do conjunto de dados** e selecione **Adicionar**.

Uma camada que existe para vários anos é listada uma vez por ano. Escolher um ano de uma camada deixa os seus outros anos esmaecidos: um conjunto de dados contém um ano por variável. ``towns_dist`` existe para um único ano, por isso é listada apenas pelo nome.

A camada de floresta, a distância até a borda da floresta e as subjurisdições devem ser variáveis explicativas: o modelo de referência (JNR) e o de janela móvel escolhem as suas entradas entre as camadas do conjunto de dados. As máscaras brutas ``roads``, ``rivers`` e ``towns`` ficam de fora, porque as suas camadas de distância contêm a informação.

.. shot: use-case-dataset | The New dataset dialog filled for the calibration dataset: Target variable loss_forest_tmf_2001_2010, Feature variables with the nine chips (forest_tmf (2001), forest_tmf_edge (2001), subj, altitude, slope, roads_dist, rivers_dist, towns_dist, protected_area), Dataset name calibration. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/use-case-dataset.png
    :alt: O conjunto de dados de calibração: um alvo e nove variáveis explicativas

Validação
"""""""""

1.  Na linha ``calibration``, selecione **Duplicar**. O diálogo abre com as mesmas escolhas.
2.  Mude a **Variável alvo** para ``loss_forest_tmf_2010_2020``.
3.  Em **Variáveis preditoras**, remova ``forest_tmf (2001)`` e ``forest_tmf_edge (2001)`` e escolha as mesmas duas camadas para 2010.
4.  Digite ``validation`` em **Nome do conjunto de dados** e selecione **Adicionar**.

Os dois conjuntos de dados agora contêm variáveis explicativas com os mesmos nomes, tomadas no início do seu próprio período. É isso que permite aplicar a um deles um modelo treinado no outro.

Sortear a amostra de treinamento
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Os modelos estatísticos aprendem a partir de pontos, não de todos os pixels. Na etapa `Amostragem <risk-sampling_>`_, a analista os sorteia dentro da floresta de 2001, com tantos pontos desmatados quanto estáveis:

1.  Selecione **Novo desenho amostral**.
2.  Em **Desenho amostral**, escolha "stratified".
3.  Em **Raster de estratos**, escolha ``loss_forest_tmf_2001_2010``: os seus dois valores, 0 e 1, são as duas classes.
4.  Em **Variável de máscara (opcional)**, escolha ``forest_tmf (2001)``.
5.  Em **Alocação**, escolha "deforisk", que sorteia o número solicitado de pontos de cada classe.
6.  Mantenha 10000 em **Número de amostras** e 1234 em **Semente aleatória** (em **Avançado**), os valores do tutorial do plugin: a amostra contém 10000 pontos por classe.
7.  Digite ``sample_2001_2010`` em **Nome da amostra** e selecione **Adicionar**.

O modelo de referência (JNR) e o de janela móvel leem camadas inteiras e não precisam de amostra.

Treinar cinco modelos
^^^^^^^^^^^^^^^^^^^^^

A etapa `Treinar <risk-train_>`_ fica bloqueada com "Crie primeiro um conjunto de dados" até que exista um conjunto de dados. A Martinica é pequena, por isso a analista treina as cinco famílias com o conjunto de dados ``calibration``. `Os modelos <risk-models_>`_ explica cada família.

O modelo de referência (JNR)
""""""""""""""""""""""""""""

1.  Selecione **Novo modelo** e escolha **Referência (JNR)** em **Modelo**.
2.  Em **Conjunto de dados**, escolha ``calibration``.
3.  Em **Variáveis**, escolha:

    -   **Variável de perda florestal**: ``loss_forest_tmf_2001_2010``;
    -   **Variável de borda da floresta**: ``forest_tmf_edge``;
    -   **Variável de floresta**: ``forest_tmf``; e
    -   **Variável de subjurisdição**: ``subj``.

4.  Mantenha ``v1`` em **Nome do modelo** e selecione **Adicionar**. O modelo é salvo como ``jnr_v1``.

.. shot: use-case-train-jnr | The New model dialog filled for the benchmark: Model Benchmark (JNR), Dataset calibration, the Variables section with Forest-loss variable loss_forest_tmf_2001_2010, Forest-edge variable forest_tmf_edge, Forest variable forest_tmf, Subjurisdiction variable subj, Model name v1 with its "Saved as" line. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/use-case-train-jnr.png
    :alt: O formulário do modelo de referência (JNR) com as suas quatro camadas escolhidas

A janela móvel
""""""""""""""

A analista repete o procedimento com **Janela móvel** e as mesmas três camadas (esse modelo não tem subjurisdição). Em **Parâmetros avançados**, **Tamanhos de janela (px, separados por vírgula)** passa do seu padrão para ``11, 21``: o modelo, ``mw_v1``, vai produzir um mapa de risco por janela.

Os modelos estatísticos
"""""""""""""""""""""""

O aplicativo oferece três modelos estatísticos, e a analista treina todos eles com os seus parâmetros padrão. O procedimento é o mesmo para cada um:

1.  Selecione **Novo modelo** e escolha **GLM (Regressão logística)**, **Random Forest** ou **iCAR (modelo espacial bayesiano)**.
2.  Em **Conjunto de dados**, escolha ``calibration``; em **Amostra**, escolha ``sample_2001_2010``.
3.  Abra **Parâmetros avançados**. **Fórmula do modelo** vem preenchida com o alvo e todas as variáveis explicativas do conjunto de dados. Apague o termo ``C(forest_tmf)`` e o ``+`` antes dele: a amostra foi sorteada dentro da floresta, de modo que essa camada tem o mesmo valor em todos os pontos e não explica nada.
4.  Mantenha ``v1`` em **Nome do modelo** e selecione **Adicionar**. Os modelos são salvos como ``glm_v1``, ``rf_v1`` e ``icar_v1``.

**iCAR (modelo espacial bayesiano)** é ajustado por amostragem, com 4000 iterações de aquecimento (burn-in) e 4000 iterações mantidas por padrão, e é o mais lento dos cinco. Cada categoria de uma variável explicativa categórica, como ``subj``, aumenta o seu tempo de treinamento; o diálogo avisa quando prevê que o treinamento será lento.

Cada modelo aparece na lista com o status "em execução" e depois "pronto". **Detalhes** em uma linha abre o que o modelo aprendeu, na sua aba **Estatísticas**: para o modelo de referência (JNR), a distância até a borda da floresta dentro da qual ocorreu a maior parte do desmatamento; para o GLM, o coeficiente de cada preditora; para a floresta aleatória, a importância de cada variável explicativa. Esses valores descrevem o ajuste aos dados de calibração, não a exatidão do mapa.

Neste exemplo, o modelo de referência (JNR), o modelo de janela móvel, o GLM e a floresta aleatória são treinados em poucos segundos cada um. O modelo iCAR mantém as suas iterações padrão; o diálogo avisa que ele poderia levar cerca de 12 min, principalmente por causa das 34 categorias de ``subj``, e o treinamento leva cerca de 14 minutos.

Na aba **Estatísticas**, o **Limiar de distância (m)** do modelo de referência é 330: 99,54 % do desmatamento de 2001 a 2010 fica a menos de 330 m da borda da floresta (o tutorial do plugin encontra 240 m). O coeficiente mais forte do GLM é o de ``forest_tmf_edge``, cerca de −4,8, seguido pelos de ``altitude`` (cerca de −0,6) e ``slope`` (cerca de −0,4). Os três são negativos: o risco diminui com a distância até a borda da floresta, com a altitude e com a declividade. A floresta aleatória também coloca ``forest_tmf_edge`` em primeiro lugar na sua **Importância das variáveis**.

Predizer os mapas de risco
^^^^^^^^^^^^^^^^^^^^^^^^^^

A etapa `Inferência <risk-inference_>`_ aplica um modelo treinado a um conjunto de dados. Até lá, ela fica bloqueada com "Treine primeiro um modelo". A analista faz oito execuções com **Nova predição**, uma por modelo e conjunto de dados da tabela:

.. list-table::
    :header-rows: 1

    *   -   **Modelo treinado**
        -   **Conjunto de dados**
        -   Outros campos
        -   Mapas criados
    *   -   ``jnr_v1``
        -   ``calibration``
        -   Nenhum
        -   ``jnr_v1__calibration``
    *   -   ``mw_v1``
        -   ``calibration``
        -   **Tamanhos de janela**: as duas janelas, ambas selecionadas
        -   ``mw_v1__calibration_w11`` e ``_w21``
    *   -   ``glm_v1``, ``rf_v1`` e ``icar_v1``
        -   ``calibration``
        -   **Camada de máscara**: ``forest_tmf (2001)``
        -   ``glm_v1__calibration__forest_tmf_2001``, e o mesmo para ``rf_v1`` e ``icar_v1``
    *   -   ``glm_v1``, ``rf_v1`` e ``icar_v1``
        -   ``validation``
        -   **Camada de máscara**: ``forest_tmf (2010)``
        -   ``glm_v1__validation__forest_tmf_2010``, e o mesmo para ``rf_v1`` e ``icar_v1``

Para cada execução, a analista mantém o **Nome da predição** sugerido e seleciona **Adicionar**. Os modelos estatísticos pedem uma máscara porque podem predizer em todos os pixels: a floresta no início do período restringe o mapa aos pixels que ainda podem ser desmatados. **Camada de máscara** começa vazia, porque o aplicativo pré-seleciona apenas uma camada de floresta de Hansen.

.. note::

    Um modelo de referência (JNR) ou de janela móvel procura no conjunto de dados, pelo nome, a camada escolhida como a sua **Variável de perda florestal**. O conjunto de dados ``validation`` não contém ``loss_forest_tmf_2001_2010``, de modo que uma execução de ``jnr_v1`` ou ``mw_v1`` sobre ele falha. Os modelos estatísticos precisam apenas das suas variáveis explicativas, que têm os mesmos nomes nos dois conjuntos de dados: são eles os aplicados a ambos.

**Mostrar no mapa** em uma linha desenha o mapa com a legenda **Risco de desmatamento**, de **Menor risco** a **Maior risco**. Os nove mapas têm o mesmo padrão geral: o risco é mais alto na borda da floresta, ao longo das estradas e em torno das áreas já desmatadas, e diminui em direção ao interior da floresta.

.. shot: use-case-risk-map | The Inference step with the eight prediction rows ready (mw_v1__calibration holds the two windows) and glm_v1__validation__forest_tmf_2010 shown on the map over the whole island, with the Deforestation risk legend (Lower risk to Higher risk). No crop.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/use-case-risk-map.png
    :alt: Os nove mapas de risco do projeto e um deles no mapa da Martinica

Validar e escolher um modelo
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

A etapa `Avaliação <risk-evaluation_>`_ avalia todos os mapas contra o mesmo desmatamento observado. A analista usa o período de validação, que nenhum modelo viu durante o treinamento:

1.  Selecione **Nova avaliação**.
2.  Em **Referência — desmatamento observado**, escolha ``loss_forest_tmf_2010_2020``. **Intervalo (anos)** é preenchido com 10, lido nos dois anos do nome.
3.  Em **Floresta no início do período**, escolha ``forest_tmf (2010)``.
4.  Deixe **Mapas a avaliar (vazio = todos)** vazio: os nove mapas são avaliados.
5.  Digite ``50, 100`` em **Tamanho(s) de célula — grade grosseira (pixels)**, as células pequenas que convêm a uma ilha. Em uma grade de 30 m, as células têm 1,5 km e 3 km de lado.
6.  Selecione **Adicionar**.

A execução é listada com a sua referência e o seu número de mapas. **Detalhes** na sua linha abre os resultados em três abas.

**Tabela** tem uma linha por mapa e por tamanho de célula, com quatro índices. MedAE, RMSE e wRMSE são erros, em hectares de desmatamento por célula: quanto menores, melhor. R² é o quadrado da correlação entre os valores preditos e os observados nas células: quanto maior, melhor. A analista ordena os mapas pelo wRMSE, que pondera cada célula pela sua área de floresta, e usa o R² para confirmar a ordem.

Neste exemplo, a grade tem 588 células de 50 pixels (225 ha) e 169 células de 100 pixels (900 ha). A tabela abaixo traz os índices dos nove mapas nos dois tamanhos de célula, em hectares exceto o R², do menor wRMSE para o maior:

.. list-table::
    :header-rows: 1

    *   -   Mapa
        -   wRMSE (50 / 100 px)
        -   R² (50 / 100 px)
        -   RMSE (50 / 100 px)
        -   MedAE (50 / 100 px)
    *   -   ``rf_v1__validation__forest_tmf_2010``
        -   7,99 / 22,79
        -   0,65 / 0,78
        -   6,97 / 19,16
        -   2,9 / 7,43
    *   -   ``glm_v1__validation__forest_tmf_2010``
        -   8,28 / 23,53
        -   0,63 / 0,76
        -   7,24 / 19,93
        -   2,85 / 7,46
    *   -   ``icar_v1__validation__forest_tmf_2010``
        -   8,43 / 24,53
        -   0,62 / 0,75
        -   7,35 / 20,6
        -   2,59 / 8,02
    *   -   ``jnr_v1__calibration``
        -   11,0 / 37,66
        -   0,72 / 0,83
        -   9,67 / 31,53
        -   5,32 / 15,82
    *   -   ``glm_v1__calibration__forest_tmf_2001``
        -   11,88 / 42,41
        -   0,64 / 0,73
        -   11,7 / 39,44
        -   5,7 / 16,34
    *   -   ``rf_v1__calibration__forest_tmf_2001``
        -   11,94 / 42,51
        -   0,64 / 0,74
        -   11,72 / 39,49
        -   5,59 / 17,63
    *   -   ``icar_v1__calibration__forest_tmf_2001``
        -   12,12 / 43,42
        -   0,63 / 0,72
        -   11,91 / 40,22
        -   5,96 / 17,19
    *   -   ``mw_v1__calibration_w21``
        -   20,27 / 73,94
        -   0,21 / 0,35
        -   26,35 / 83,69
        -   8,25 / 25,29
    *   -   ``mw_v1__calibration_w11``
        -   28,23 / 105,6
        -   0,12 / 0,25
        -   40,19 / 127,56
        -   12,23 / 40,56

Os três mapas ``validation`` têm o menor wRMSE nos dois tamanhos de célula, e ``rf_v1__validation__forest_tmf_2010`` fica em primeiro lugar. O modelo de referência (JNR) tem o maior R² nos dois tamanhos. Os dois mapas de janela móvel têm as piores pontuações, com a janela de 21 pixels à frente da de 11 pixels. O tutorial do plugin aponta o iCAR como o melhor (R² 0,65 a 50 px); aqui, os três modelos estatísticos ficam próximos uns dos outros.

**Gráficos** desenha um gráfico por índice, com uma barra por mapa, o que torna a classificação visível de relance.

.. shot: use-case-evaluation | The evaluation dialog of the run whose truth is loss_forest_tmf_2010_2020, on the Table tab: the nine maps with MedAE, R², RMSE and wRMSE at cell sizes 50 and 100. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/use-case-evaluation.png
    :alt: Os índices de exatidão dos nove mapas de risco em relação ao desmatamento de 2010 a 2020

**Pred. vs obs.** plota, para um mapa, o desmatamento predito em cada célula contra o desmatamento ali observado. Com um bom mapa, os pontos ficam ao longo da diagonal. Pontos muito acima dela são células em que o mapa esperava mais desmatamento do que ocorreu; pontos muito abaixo dela são células em que se abriu uma nova frente que o mapa não previu.

.. shot: use-case-pred-obs | The same evaluation dialog on the Pred. vs obs. tab, Cell size (pixels) 50, with the chart of the best-ranked map, rf_v1__validation__forest_tmf_2010: Observed deforestation (ha) on the horizontal axis, Predicted deforestation (ha) on the vertical axis, one point per grid cell. Crop to the dialog.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/use-case-pred-obs.png
    :alt: Desmatamento predito versus observado por célula da grade para o melhor mapa

Ao ler a comparação, a analista tem três coisas em mente:

-   O modelo de referência (JNR) é o ponto de comparação. Um modelo só compensa o trabalho adicional se superar claramente ``jnr_v1__calibration``.
-   Os dois mapas de janela móvel diferem apenas pela janela: o melhor indica qual tamanho de vizinhança convém à ilha.
-   Cada modelo estatístico tem dois mapas, que respondem a perguntas diferentes. Os mapas ``calibration`` foram desenhados com a floresta de 2001, como os mapas de referência (JNR) e de janela móvel, de modo que são eles que devem ser comparados com esses. Os mapas ``validation`` usam a floresta de 2010 e mostram o que os modelos produzem com camadas atualizadas.

.. tip::

    Uma segunda avaliação com ``loss_forest_tmf_2001_2010``, ``forest_tmf (2001)`` e os mapas do conjunto de dados ``calibration`` mostra como cada modelo se ajusta ao período em que foi treinado. Um modelo que se sai muito melhor ali do que no período de validação aprendeu o passado de perto demais.

Neste exemplo, a analista fica com ``rf_v1__validation__forest_tmf_2010``, o mapa com o menor wRMSE: 7,99 ha contra 11,0 ha do modelo de referência (JNR) a 50 px, e 22,79 ha contra 37,66 ha a 100 px. O modelo de referência mantém o maior R² (0,72 e 0,83, contra 0,65 e 0,78). Parte da vantagem da floresta aleatória vem das suas camadas atualizadas: com a floresta de 2001, o modelo de referência supera os três mapas ``calibration`` dos modelos estatísticos em todos os índices.

Alocar o desmatamento a um projeto
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

O programa espera 4000 ha de desmatamento na ilha nos próximos dez anos (o valor de exemplo do tutorial do plugin). Um projeto dentro da ilha precisa da sua parcela desse total. A ferramenta `Alocação de desmatamento <risk-allocation_>`_, em **Ferramentas**, distribui o valor jurisdicional sobre o mapa de risco e soma o que cai dentro do projeto:

1.  Abra **Ferramentas**, depois **Alocação de desmatamento**, e selecione **Nova alocação**.
2.  Em **Mapa de risco**, escolha o mapa selecionado na avaliação, aqui ``rf_v1__validation__forest_tmf_2010``.
3.  Deixe **Tabela de taxas de desmatamento** em **Automática — resolvida a partir da predição**. Para um mapa de referência (JNR) ou de janela móvel, é usada a tabela salva com o mapa. Para um mapa GLM, Random Forest ou iCAR, a tabela é calculada quando a execução começa, e **Floresta no início do período (tabela de taxas)** aparece, preenchido com a máscara usada na predição: mantenha-o.
4.  Em **Limites do projeto**, escolha **Distrito**, depois Martinique, a sua unidade de primeiro nível La Trinite e o distrito Gros-Morne, que representa a área de projeto. Um projeto real usaria **Arquivo vetorial** com o seu próprio limite.
5.  Em **Máscara de floresta**, escolha ``forest_tmf (2020)``, para que apenas a floresta ainda em pé na data mais recente seja contada.
6.  Digite 4000 em **Desmatamento jurisdicional esperado (ha)** e 10 em **Período de previsão (anos)**.
7.  Em **Mapa de densidade de desmatamento**, escolha **Apenas os limites do projeto**.
8.  Mantenha o **Nome da execução** sugerido e selecione **Adicionar**.

Quando a execução está pronta, a sua linha mostra o valor **Anual**, em ha/ano. **Detalhes** acrescenta o valor **Período inteiro**, em ha: o desmatamento esperado dentro do projeto ao longo dos dez anos. **Mostrar mapa de densidade** desenha o mapa de densidade, em hectares por pixel e por ano, que mostra onde, dentro do projeto, o desmatamento é esperado.

Neste exemplo, ``allocation_1`` aloca 16,8 ha/ano a Gros-Morne, 168,5 ha ao longo dos dez anos: cerca de 4 % dos 4000 ha esperados na ilha (o tutorial do plugin aloca 10,7 ha/ano).

.. shot: use-case-allocation | The Deforestation allocation tool after the run: the allocation_1 row with its Annual figure, 16.8 ha/yr, and the density map of Gros-Morne shown on the map with its legend "Deforestation density (ha/pixel/year)". No crop.

.. figure:: https://raw.githubusercontent.com/sepal-contrib/spatial-risk-module/release/doc/pt/img/use-case-allocation.png
    :alt: A execução de alocação e o mapa de densidade de desmatamento da área de projeto

.. important::

    A alocação distribui o valor que a analista informou: ela não prevê quanta floresta a ilha vai perder. Ela só é tão boa quanto esse valor e quanto o mapa de risco, e é por isso que o mapa é validado antes.

Próximos passos
^^^^^^^^^^^^^^^

A partir daqui, a analista pode:

-   adicionar preditoras (fogo, clima) em `Variáveis <risk-variables_>`_, duplicar os conjuntos de dados com as novas variáveis explicativas e treinar os modelos estatísticos de novo, para ver se os índices melhoram;
-   seguir os períodos histórico e de projeção de `Método e contexto <risk-background_>`_ para fazer o mapa que uma alocação real usaria;
-   avaliar com mais tamanhos de célula (por exemplo 50, 100, 300) para verificar se a classificação se mantém em outras escalas; e
-   selecionar **Salvar** antes de fechar o aplicativo e reabrir o projeto mais tarde em `Projeto <risk-project_>`_ para continuar.

.. _risk-references:

Referências
-----------

Método e software:

-   Vieilledent G. 2021. forestatrisk: a Python package for modelling and forecasting deforestation in the tropics. Journal of Open Source Software 6(59): 2975. https://doi.org/10.21105/joss.02975
-   Vieilledent G. et al. 2023. Spatial scenario of tropical deforestation and carbon emissions for the 21st century. bioRxiv 485306. https://doi.org/10.1101/2022.03.22.485306
-   Pacote Python forestatrisk: https://ecology.ghislainv.fr/forestatrisk
-   Pacote Python riskmapjnr: https://ecology.ghislainv.fr/riskmapjnr
-   Plugin deforisk para QGIS: https://deforisk-qgis-plugin.org/ (código-fonte: https://github.com/ghislainv/deforisk-qgis-plugin; https://doi.org/10.5281/zenodo.12593893)
-   Verra. 2021. JNR Risk Mapping Tool, v0.1 (draft).
-   Verra. 2024. VT0007 Unplanned Deforestation Allocation (UDef-A), v1.0.
-   Verra. VMD0055.

Fontes de dados do catálogo de variáveis:

-   Cobertura florestal e desmatamento: Hansen M.C. et al. 2013. High-resolution global maps of 21st-century forest cover change. Science 342(6160): 850-853. https://doi.org/10.1126/science.1244693. Hansen Global Forest Change: https://developers.google.com/earth-engine/datasets/catalog/UMD_hansen_global_forest_change_2025_v1_13
-   Cobertura florestal, desmatamento e degradação: Vancutsem C. et al. 2021. Long-term (1990-2019) monitoring of forest cover changes in the humid tropics. Science Advances 7(10): eabe1603. https://doi.org/10.1126/sciadv.abe1603. JRC Tropical Moist Forest: https://developers.google.com/earth-engine/datasets/catalog/projects_JRC_TMF_v1_2024_AnnualChanges
-   Altitude e declividade: NASA SRTM 30 m, https://developers.google.com/earth-engine/datasets/catalog/USGS_SRTMGL1_003; Copernicus GLO-30, https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_DEM_GLO30 (© DLR e.V. 2010-2014 e © Airbus Defence and Space GmbH 2014-2018, fornecido no âmbito do COPERNICUS pela União Europeia e pela ESA); NASADEM, https://developers.google.com/earth-engine/datasets/catalog/NASA_NASADEM_HGT_001
-   Áreas protegidas: UNEP-WCMC e IUCN, Protected Planet. World Database on Protected Areas (WDPA), https://developers.google.com/earth-engine/datasets/catalog/WCMC_WDPA_current_polygons; WD-OECM, https://developers.google.com/earth-engine/datasets/catalog/WCMC_WDOECM_current_polygons
-   Rios: OSM Water Layer, https://gee-community-catalog.org/projects/osm_water/
-   Estradas: OpenStreetMap, https://www.openstreetmap.org/; Meijer J.R. et al. 2018. Global patterns of current and future road infrastructure (GRIP4). Environmental Research Letters 13: 064006. https://doi.org/10.1088/1748-9326/aabd42 (PBL/GLOBIO, CC BY 4.0), https://gee-community-catalog.org/projects/grip/
-   Cidades: JRC Global Human Settlement Layer (GHSL), superfície construída, https://developers.google.com/earth-engine/datasets/catalog/JRC_GHSL_P2023A_GHS_BUILT_S; modelo de assentamentos (SMOD), https://developers.google.com/earth-engine/datasets/catalog/JRC_GHSL_P2023A_GHS_SMOD
-   Subjurisdições: FAO Global Administrative Unit Layers (GAUL), https://developers.google.com/earth-engine/datasets/catalog/FAO_GAUL_2015_level2
-   Precipitação, temperatura e períodos secos: Copernicus Climate Change Service, ERA5-Land Monthly Aggregates, https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_MONTHLY_AGGR, e Daily Aggregates, https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_DAILY_AGGR; Climate Hazards Center UCSB, CHIRPS Daily, https://developers.google.com/earth-engine/datasets/catalog/UCSB-CHG_CHIRPS_DAILY
-   Área queimada e histórico de fogo: NASA LP DAAC, MODIS MCD64A1, https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MCD64A1; VIIRS VNP64A1, https://developers.google.com/earth-engine/datasets/catalog/NASA_VIIRS_002_VNP64A1
-   Focos ativos: NASA LP DAAC, MODIS MOD14A1 e MYD14A1, https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MOD14A1; VIIRS VNP14A1, https://developers.google.com/earth-engine/datasets/catalog/NASA_VIIRS_002_VNP14A1; NASA FIRMS, https://developers.google.com/earth-engine/datasets/catalog/FIRMS
-   Água superficial: Pekel J.-F. et al. 2016. Nature 540: 418-422. JRC Global Surface Water v1.4, https://developers.google.com/earth-engine/datasets/catalog/JRC_GSW1_4_GlobalSurfaceWater
-   Cobertura da terra, desmatamento, fogo, extração de madeira e água na América do Sul: MapBiomas, CC-BY-SA 4.0, https://mapbiomas.org
