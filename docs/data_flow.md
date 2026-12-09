# Data flow

```mermaid
flowchart LR
    SRC[("<i class='fa fa-microscope fa-2x'></i><br/>Source image")]

    %% The order of the arrows below steers the layout (the order of the
    %% blocks does not): this order keeps the flows from crossing in
    %% mermaid-cli 12.2.0, which the docs workflow renders with. A subgraph
    %% linked to the outside is laid out left to right whatever its direction.
    subgraph NAP["napari"]
        direction LR
        subgraph EMP["`**empanada-napari**`"]
            WID["<i class='fa fa-sliders fa-2x'></i><br/>napari widget"]
            MODEL["<i class='fa fa-brain fa-2x'></i><br/>MitoNet segmentation model"]
            POST["<i class='fa fa-tags fa-2x'></i><br/>label classes, object counts"]
        end
        LAYER["<i class='fa fa-image fa-2x'></i><br/>image layer"]
        subgraph READER["`**napari-meta-tiff reader**`"]
            IMC1["<i class='fa fa-right-left fa-2x'></i><br/>imaging-metadata-converter"]
        end
    end

    OMEZ["<i class='fa fa-layer-group fa-2x'></i><br/>ome-zarr-py"]
    FMI["<i class='fa fa-boxes-packing fa-2x'></i><br/>fair-metadata-integration"]
    IMC2["<i class='fa fa-right-left fa-2x'></i><br/>imaging-metadata-converter"]

    subgraph OUTG["<br/><div style='text-align:center'><i class='fa fa-box-archive fa-2x'></i><br/>Run RO-Crate</div>"]
        direction TB
        ZARR[("<i class='fa fa-database fa-2x'></i><br/>OME-Zarr<br/>+ RO-Crate")]
        RUN["<i class='fa fa-file-lines fa-2x'></i><br/>workflow config,<br/>run parameters"]
    end

    WID -- "parameters" --> MODEL
    WID -- "run<br/>parameters" --> FMI
    FMI --> RUN
    SRC -- "pixels" --> READER
    READER --> LAYER
    LAYER -- "image" --> MODEL
    MODEL -- "labels" --> POST
    POST -- "measurements" --> FMI
    FMI --> ZARR
    POST -- "labels +<br/>classes" --> OMEZ
    LAYER -- "image" --> OMEZ
    OMEZ -- "image +<br/>labels" --> ZARR
    SRC -- "vendor<br/>metadata" --> IMC1
    IMC1 -- "pixel size,<br/>position" --> LAYER
    READER --> LAYER
    LAYER -- "vendor<br/>metadata" --> IMC2
    IMC2 -- "common<br/>metadata" --> FMI
    FMI --> ZARR

    %% image: blue; labels: violet, the mix of labels + classes (magenta)
    %% and object counts (cyan) it splits into; metadata: orange;
    %% run parameters: brown
    linkStyle 0,1,2 stroke:#795548,stroke-width:3px,color:#3e2723
    linkStyle 3,4,5,10,11 stroke:#1565c0,stroke-width:3px,color:#0d47a1
    linkStyle 6 stroke:#7b1fa2,stroke-width:3px,color:#4a148c
    linkStyle 7,8 stroke:#00acc1,stroke-width:3px,color:#006064
    linkStyle 9 stroke:#d81b60,stroke-width:3px,color:#880e4f
    linkStyle 12,13,14,15,16,17 stroke:#ef6c00,stroke-width:3px,color:#e65100

    %% Mermaid sizes a label before the icon font and any bold set by a style
    %% apply, so either would crop it: the icons sit on a line of their own,
    %% and the bold box titles are markdown strings, which are sized as bold
    %% The icons are written as HTML, not fa:, to give them Font Awesome's fa-2x size
    %% The Run RO-Crate title starts with a line break, without which its icon sits on the
    %% box's border, and is centred in a div: a box title is otherwise aligned left
    %% component colours follow each project's logo:
    %% napari purple, empanada gold, NL-BioImaging green
    classDef data fill:#eceff1,stroke:#90a4ae,color:#263238
    classDef empanada fill:#fff8e1,stroke:#c8901a,stroke-width:2px,color:#5d3a00
    classDef nlbi fill:#e8f5e9,stroke:#3faa4a,stroke-width:3px,color:#1b5e20
    classDef napari fill:#ffffff,stroke:#5a4c6e,stroke-width:2px,color:#3b2f4a
    classDef other fill:#ffffff,stroke:#90a4ae,color:#37474f

    class SRC,ZARR,RUN data
    class WID,MODEL,POST empanada
    class IMC1,IMC2,FMI nlbi
    class OMEZ other
    class LAYER napari

    style NAP fill:#efeaf4,stroke:#5a4c6e,stroke-width:2px,color:#3b2f4a
    style READER fill:#f1f8f2,stroke:#3faa4a,stroke-width:3px,color:#1b5e20
    style OUTG fill:#f5f5f5,stroke:#546e7a,stroke-width:2px,color:#263238
    style EMP fill:#fbe7b0,stroke:#c8901a,stroke-width:3px,color:#5d3a00
```
