# Data flow

```mermaid
flowchart LR
    SRC[("<i class='fa fa-microscope fa-2x'></i><br/>Source image")]

    %% Declaration order sets the lanes, top to bottom: the run parameters,
    %% the image and its segmentation, then the acquisition metadata, so that
    %% the flows run side by side instead of across each other. A subgraph
    %% linked to the outside is laid out left to right whatever its direction.
    subgraph NAP["napari"]
        direction LR
        subgraph EMP["`**empanada-napari**`"]
            WID["<i class='fa fa-sliders fa-2x'></i><br/>napari widget"]
            MODEL["<i class='fa fa-brain fa-2x'></i><br/>MitoNet segmentation model"]
            POST["<i class='fa fa-tags fa-2x'></i><br/>label classes, object counts"]
        end
        subgraph READER["`**napari-meta-tiff reader**`"]
            IMC1["<i class='fa fa-right-left fa-2x'></i><br/>imaging-metadata-converter"]
        end
    end

    OMEZ["<i class='fa fa-layer-group fa-2x'></i><br/>ome-zarr-py"]
    FMI["<i class='fa fa-boxes-packing fa-2x'></i><br/>fair-metadata-integration"]
    IMC2["<i class='fa fa-right-left fa-2x'></i><br/>imaging-metadata-converter"]

    OUT[("<i class='fa fa-box-archive fa-2x'></i><br/>RO-Crate")]

    WID -- "parameters" --> MODEL
    WID -- "run parameters" --> FMI
    SRC -- "pixels" --> READER
    READER -- "image" --> MODEL
    MODEL -- "labels" --> POST
    POST -- "labels + classes" --> OMEZ
    READER -- "image" --> OMEZ
    OMEZ -- "OME-Zarr" --> FMI
    POST -- "measurements" --> FMI
    SRC -- "vendor metadata" --> IMC1
    READER -- "vendor metadata" --> IMC2
    IMC2 -- "common metadata" --> FMI
    FMI --> OUT

    %% image: blue; labels: violet, the mix of labels + classes (magenta)
    %% and object counts (cyan) it splits into; metadata: orange;
    %% run parameters: brown; output: near black
    linkStyle 2,3,6,7 stroke:#1565c0,stroke-width:3px,color:#0d47a1
    linkStyle 4 stroke:#7b1fa2,stroke-width:3px,color:#4a148c
    linkStyle 5 stroke:#d81b60,stroke-width:3px,color:#880e4f
    linkStyle 8 stroke:#00acc1,stroke-width:3px,color:#006064
    linkStyle 9,10,11 stroke:#ef6c00,stroke-width:3px,color:#e65100
    linkStyle 0,1 stroke:#795548,stroke-width:3px,color:#3e2723
    linkStyle 12 stroke:#212121,stroke-width:4px

    %% Mermaid sizes a label before the icon font and any bold set by a style
    %% apply, so either would crop it: the icons sit on a line of their own,
    %% and the bold box titles are markdown strings, which are sized as bold
    %% The icons are written as HTML, not fa:, to give them Font Awesome's fa-2x size
    %% component colours follow each project's logo:
    %% napari purple, empanada gold, NL-BioImaging green
    classDef data fill:#eceff1,stroke:#90a4ae,color:#263238
    classDef empanada fill:#fff8e1,stroke:#c8901a,stroke-width:2px,color:#5d3a00
    classDef nlbi fill:#e8f5e9,stroke:#3faa4a,stroke-width:3px,color:#1b5e20
    classDef other fill:#ffffff,stroke:#90a4ae,color:#37474f

    class SRC,OUT data
    class WID,MODEL,POST empanada
    class IMC1,IMC2,FMI nlbi
    class OMEZ other

    style NAP fill:#efeaf4,stroke:#5a4c6e,stroke-width:2px,color:#3b2f4a
    style READER fill:#f1f8f2,stroke:#3faa4a,stroke-width:3px,color:#1b5e20
    style EMP fill:#fbe7b0,stroke:#c8901a,stroke-width:3px,color:#5d3a00
```
