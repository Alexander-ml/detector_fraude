# Diagramas

## Arquitectura por capas

```mermaid
flowchart LR
    subgraph Config
      E[esquema.json]
      R[reglas.json]
    end
    subgraph Datos
      L[cargador] --> V[validador] --> C[variables]
    end
    subgraph Nucleo
      F[FabricaReglas] --> M[MotorReglas]
      M --> P[puntaje]
    end
    subgraph Alertas
      GA[GestorAlertas] --> O1[ObservadorBitacora]
      GA --> O2[ObservadorInterfaz]
      GA --> O3[ObservadorExportacion]
    end
    subgraph Auditoria
      B[Bitacora]
      BF[Benford]
      ME[Metricas]
    end
    UI[Interfaz Streamlit]
    E --> V
    R --> F
    C --> M
    P --> GA
    O1 --> B
    M --> ME
    UI --> GA
    UI --> BF
    UI --> ME
```

## Clases (herencia, agregación, composición)

```mermaid
classDiagram
    class Regla {
      <<abstract>>
      +codigo
      +peso
      +evaluar(df)* Series
    }
    Regla <|-- ReglaMontoAtipico
    Regla <|-- ReglaVelocidad
    Regla <|-- ReglaViajeImposible
    Regla <|-- ReglaPruebaTarjeta
    Regla <|-- ReglaBeneficiarioNuevo
    Regla <|-- ReglaDispositivoNuevo
    class FabricaReglas { +crear(config) Regla }
    FabricaReglas ..> Regla : crea
    class MotorReglas { +evaluar(df) DataFrame }
    MotorReglas o-- Regla : agrega
    class Observador { <<abstract>> +actualizar(alerta, evento)* }
    Observador <|-- ObservadorBitacora
    Observador <|-- ObservadorInterfaz
    Observador <|-- ObservadorExportacion
    class GestorAlertas { +crear_alertas() +cambiar_estado() +suscribir() }
    GestorAlertas o-- Observador : agrega
    GestorAlertas --> Alerta : gestiona
    Alerta *-- DetalleRegla : compone
    ObservadorBitacora --> Bitacora
```

## Estados de una alerta

```mermaid
stateDiagram-v2
    [*] --> nueva
    nueva --> en_revision
    en_revision --> escalada
    en_revision --> falso_positivo
    en_revision --> fraude_confirmado
    escalada --> falso_positivo
    escalada --> fraude_confirmado
    falso_positivo --> [*]
    fraude_confirmado --> [*]
```
