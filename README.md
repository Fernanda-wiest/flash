```mermaid
classDiagram
    direction TB
 
    namespace dados {
        class Tomografia {
            -str pasta
            -ndarray voxels
            -float dx, dy, dz
            +carregar()
            +fatia(k) ndarray
            +densidade() ndarray
        }
        class ContornoTumor {
            -Tomografia tomo
            -dict contornos
            +marcar_manual(k, pontos)
            +marcar_por_limiar(k, hu_min, hu_max)
        }
        class Paciente {
            <<dataclass>>
            +int idade
            +float peso_kg
            +float altura_cm
            +str sexo
            +str tipo_tumor
            +str orgao_vizinho
            +bool quimio_junto
            +bool radioterapia_previa
        }
        class ParametrosTumor {
            <<dataclass>>
            +float alfa
            +float alfa_beta
            +float tk_dias
            +float d_prolif
            +float densidade_celulas
            +str fonte
            +do_csv(tipo_tumor)$ ParametrosTumor
        }
    }
 
    namespace geometria {
        class GeometriaTumor {
            -ContornoTumor contorno
            +area_green(pontos)$ float
            +areas_por_fatia()
            +volume_riemann() float
            +volume_simpson() float
            +volume_elipsoide(d1, d2, d3)$ float
            +centroide() ndarray
            +profundidade() float
        }
    }
 
    namespace radiobiologia {
        class ModeloLQ {
            -float alfa
            -float beta
            +sobrevivencia(d, n) float
            +bed(d, n) float
            +eqd2(d, n) float
        }
        class Crescimento {
            -ParametrosTumor p
            +dose_perdida(T) float
            +dose_extra_necessaria(d) float
        }
        class Esquema {
            <<abstract>>
            #float d
            #int n
            #ModeloLQ lq
            #Crescimento crescimento
            +duracao_dias()* float
            +bed_efetiva() float
        }
        class Convencional {
            +duracao_dias() float
        }
        class Flash {
            -float fmf
            +duracao_dias() float
            +dose_equivalente(bed, n, lq)$ float
        }
    }
 
    namespace efeitos {
        class ControleTumor {
            -float n0
            +tcp(esquema) float
        }
        class TecidoSadio {
            -float td50
            -float m
            -float n_volume
            +dose_profundidade(prof, energia)$ float
            +geud(doses, volumes) float
            +ntcp(geud, fmf) float
        }
        class DesgasteSistemico {
            +dose_integral(D, rho, dV)$ float
            +fracao_sangue(Q, t, V, n)$ float
            +risco_segundo_cancer(D)$ float
        }
    }
 
    namespace probabilidade {
        class SimulacaoMonteCarlo {
            -int n
            -Generator rng
            +fmf_ponderado(estudos)$ float
            -sortear_pacientes() dict
            +rodar() dict
        }
    }
 
    namespace api {
        class Rotas {
            <<FastAPI>>
            +post_tomografia()
            +post_contorno()
            +post_paciente()
            +get_resultado()
            +get_relatorio()
        }
        class Relatorio {
            +str AVISO
            -Paciente paciente
            -dict resultados
            +efeitos_colaterais(regiao) list
            +series_graficos() dict
            +gerar_pdf(saida)
        }
    }
 
    namespace interface_react {
        class App {
            <<componente>>
            -int etapa
            +render()
        }
        class TelaUpload {
            <<componente>>
            -File[] arquivos
            +enviarExame()
            +desenharContorno()
        }
        class FormularioPaciente {
            <<componente>>
            -Paciente dados
            +enviar()
        }
        class PainelResultados {
            <<componente>>
            -Resultado resultado
            +mostrarNumeros()
            +mostrarEfeitos()
        }
        class GraficosComparativos {
            <<componente>>
            -dict series
            +tcpPorDose()
            +ntcpPorDose()
            +celulasPorDia()
            +barrasDesgaste()
            +histogramaMonteCarlo()
        }
    }
 
    %% dados
    ContornoTumor o-- "1" Tomografia
    Paciente "1" -- "1" ParametrosTumor : tipo_tumor
 
    %% cálculo
    GeometriaTumor o-- "1" ContornoTumor
    Crescimento o-- "1" ParametrosTumor
    Esquema *-- "1" ModeloLQ
    Esquema *-- "1" Crescimento
    Esquema <|-- Convencional
    Esquema <|-- Flash
    ControleTumor ..> Esquema : usa
    TecidoSadio ..> Flash : usa fmf
    SimulacaoMonteCarlo "1" o-- "0..*" Esquema
 
    %% API
    Rotas "1" o-- "1" Relatorio
    Rotas ..> GeometriaTumor : usa
    Rotas ..> SimulacaoMonteCarlo : usa
    Relatorio ..> Paciente : usa
 
    %% interface
    App *-- TelaUpload
    App *-- FormularioPaciente
    App *-- PainelResultados
    PainelResultados *-- GraficosComparativos
    App ..> Rotas : HTTP/JSON
```
 
## Bibliotecas externas
 
| Biblioteca | Usada por | Para quê |
|---|---|---|
| pydicom | Tomografia | Ler os arquivos DICOM (`dcmread`) |
| numpy | todas as classes de cálculo | Matrizes e contas vetoriais (`ndarray`) |
| scipy | GeometriaTumor, TecidoSadio | Regra de Simpson (`integrate.simpson`) e distribuição normal (`stats.norm`) |
| fastapi | Rotas | Transformar os cálculos em rotas HTTP |
| recharts | GraficosComparativos | Gráficos na interface React |
 
## Legenda
 
| Símbolo no código | Significado |
|---|---|
| `<\|--` | herança: a classe filha **é um** tipo da mãe |
| `*--` | composição: **tem um**, e a parte não existe sem o todo |
| `o--` | agregação: **tem um**, mas a parte existe sozinha |
| `..>` | dependência: **usa** |
| `+` / `-` / `#` | público / privado / protegido |
| `$` no fim do método | método estático (aparece sublinhado) |
| `*` no fim do método | método abstrato (aparece em itálico) |
