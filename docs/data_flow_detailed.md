# Data flow (detailed)

```mermaid
flowchart TD
    %% Each linkStyle index is the position of an arrow in the list below.
    %% The arrow order keeps the lines from crossing (one crossing remains,
    %% made by the structure) in mermaid-cli 12.2.0, which the docs
    %% workflow renders with: moving an arrow changes the layout.
    SRC[("<i class='fa fa-microscope fa-2x'></i><br/>Source TIFF<br/>pixels + vendor metadata<br/>(a fame.json next to it: its FAME record)")]

    subgraph READER["`**napari-meta-tiff reader**`"]
        TF["tifffile<br/>read best series"]
        RAW["get_extra_metadata<br/>private tags, vendor XML, Exif"]
        subgraph IMC1["`**imaging-metadata-converter**`"]
            CONV1["<i class='fa fa-right-left fa-2x'></i><br/>convert_metadata"]
            SPAT["spatial_metadata<br/>pixel size, stage position, rotation"]
        end
        PX["get_pixel_size_um<br/>ImageJ / stated / TIFF resolution"]
    end

    subgraph NAP["napari"]
        IMG["<i class='fa fa-image fa-2x'></i><br/>image layer<br/>data, scale, units, axis_labels,<br/>translate, rotate<br/>metadata: raw vendor dict"]
        subgraph EMP["`**empanada-napari**`"]
            INF["<i class='fa fa-sliders fa-2x'></i><br/>2D / 3D Inference widget<br/>model config, parameters"]
            MODEL["<i class='fa fa-brain fa-2x'></i><br/>segmentation model<br/>e.g. MitoNet"]
            MEAS["Measure Labels widget<br/>save_dir"]
        end
        LBL["label layers<br/>panoptic: class x label_divisor + instance"]
    end

    subgraph FS["`**fair-segmentation**`"]
        ACT{{"Plugins > Package output<br/>run_fair.fair_output_function"}}
        CLS["class_info_from_params<br/>class names, label_divisor<br/>from the model config"]
        WCFG["workflow_config<br/>bilayers_config, run_values,<br/>segmentation_software"]
        WOZ["write_ome_zarr"]
        LC["label_classes, label_properties<br/>the class of every label value"]
        CNT["count_measurements<br/>objects per class"]
        MS["model_schema<br/>imaging model LinkML schema"]
        WAC["write_acquisition_crate"]
    end

    subgraph IMC2["`**imaging-metadata-converter**`"]
        CONV2["<i class='fa fa-right-left fa-2x'></i><br/>convert_metadata<br/>common imaging model"]
    end

    subgraph OMEZ["ome-zarr-py"]
        WI["write_image"]
        WL["write_labels"]
    end

    subgraph FMI["`**fair-metadata-integration**`"]
        WY["write_yaml"]
        ZCR["create_zarr_ro_crate"]
        BC["write_bilayers_config"]
        WP["write_parameters"]
        RCR["<i class='fa fa-boxes-packing fa-2x'></i><br/>create_ro_crate<br/>Workflow Run Crate"]
    end

    subgraph OUT["<br/><div style='text-align:center'><i class='fa fa-box-archive fa-2x'></i><br/>output/ : the run's RO-Crate</div>"]
        subgraph ZARR["image.ome.zarr (OME-Zarr 0.5)"]
            ZIMG["multiscale image"]
            ZLBL["labels/label name/<br/>image-label + class properties"]
            ZACQ["acquisition-metadata.yaml"]
            ZRC["ro-crate-metadata.json<br/>the store's crate, its preview,<br/>fame.json (the record)"]
        end
        CSV["measurements CSV<br/>(Measure Labels)"]
        CFG["config.yaml<br/>Bilayers workflow"]
        PAR["parameters.yaml"]
        RRC["ro-crate-metadata.json<br/>the run's crate"]
        PRV["ro-crate-preview.html, README.md,<br/>fame.json (the record)"]
    end

    WI --> ZIMG
    RCR --> RRC
    CONV1 --> SPAT
    WOZ -- "labels" --> LC
    RAW -- "layer.metadata" --> IMG
    MEAS -- "save_dir" --> ACT
    TF -- "pixel data" --> IMG
    BC -- "workflow:<br/>config.yaml" --> RCR
    LC -- "objects<br/>per class" --> CNT
    WP --> PAR
    ACT -- "widget values" --> WCFG
    WAC -- "acquisition<br/>metadata" --> WY
    ZLBL -. "outputs of<br/>the run's crate" .-> RRC
    WCFG -- "Bilayers config" --> BC
    SRC -. "input of the run's crate,<br/>by relative path (not copied)" .-> RRC
    WL --> ZLBL
    LBL -- "labels" --> WOZ
    CNT -- "measurements" --> WAC
    ACT -- "inference<br/>parameters" --> CLS
    ZCR --> ZRC
    WAC -- "acquisition, derivation,<br/>measurements" --> ZCR
    INF -- "widget values" --> ACT
    PX -- "scale, translate,<br/>rotate" --> IMG
    SRC -- "pixels" --> TF
    WP -- "parameter values:<br/>parameters.yaml" --> RCR
    CONV2 -- "acquisition metadata<br/>(minus SourceMap)" --> WAC
    RCR --> PRV
    CLS -- "class names,<br/>label_divisor" --> LC
    BC --> CFG
    IMG -- "image" --> MODEL
    SRC -- "vendor<br/>metadata" --> RAW
    WCFG -- "run values" --> WP
    WY --> ZACQ
    INF -- "parameters" --> MODEL
    LC -- "labels + classes" --> WL
    SPAT -- "stated<br/>pixel size" --> PX
    MS -- "conformsTo" --> WAC
    MODEL -- "panoptic<br/>labels" --> LBL
    IMG -- "layer.metadata" --> CONV2
    WCFG -- "derivation:<br/>empanada-napari version" --> WAC
    RAW -- "raw vendor<br/>metadata" --> CONV1
    WOZ -- "image" --> WI
    IMG -- "image" --> WOZ

    linkStyle 0,6,14,23,29,41,42 stroke:#1565c0,stroke-width:3px,color:#0d47a1
    linkStyle 1,26 stroke:#212121,stroke-width:3px
    linkStyle 2,4,11,19,20,22,25,30,32,35,36,38,40 stroke:#ef6c00,stroke-width:3px,color:#e65100
    linkStyle 3,16,37 stroke:#7b1fa2,stroke-width:3px,color:#4a148c
    linkStyle 5,7,9,10,13,18,21,24,28,31,33,39 stroke:#795548,stroke-width:3px,color:#3e2723
    linkStyle 8,17 stroke:#00acc1,stroke-width:3px,color:#006064
    linkStyle 12,15,27,34 stroke:#d81b60,stroke-width:3px,color:#880e4f

    %% Mermaid sizes a label before the icon font applies, so an icon sits on a
    %% line of its own; bold box titles are markdown strings, sized as bold.
    %% Component colours follow each project's logo: napari purple,
    %% empanada gold, NL-BioImaging green (fair-segmentation included).
    classDef data fill:#eceff1,stroke:#90a4ae,color:#263238
    classDef empanada fill:#fff8e1,stroke:#c8901a,stroke-width:2px,color:#5d3a00
    classDef nlbi fill:#e8f5e9,stroke:#3faa4a,stroke-width:2px,color:#1b5e20
    classDef napari fill:#ffffff,stroke:#5a4c6e,stroke-width:2px,color:#3b2f4a
    classDef other fill:#ffffff,stroke:#90a4ae,color:#37474f

    class SRC,ZIMG,ZLBL,ZACQ,ZRC,CFG,PAR,RRC,PRV,CSV data
    class INF,MODEL,MEAS empanada
    class RAW,CONV1,SPAT,PX,CONV2,WY,ZCR,BC,WP,RCR,ACT,CLS,WCFG,WOZ,LC,CNT,MS,WAC nlbi
    class TF,WI,WL other
    class IMG,LBL napari

    style READER fill:#f1f8f2,stroke:#3faa4a,stroke-width:3px,color:#1b5e20
    style IMC1 fill:#ffffff,stroke:#3faa4a,stroke-width:2px,color:#1b5e20
    style IMC2 fill:#f1f8f2,stroke:#3faa4a,stroke-width:3px,color:#1b5e20
    style FS fill:#f1f8f2,stroke:#3faa4a,stroke-width:3px,color:#1b5e20
    style FMI fill:#f1f8f2,stroke:#3faa4a,stroke-width:3px,color:#1b5e20
    style NAP fill:#efeaf4,stroke:#5a4c6e,stroke-width:2px,color:#3b2f4a
    style EMP fill:#fbe7b0,stroke:#c8901a,stroke-width:3px,color:#5d3a00
    style OMEZ fill:#ffffff,stroke:#90a4ae,stroke-width:2px,color:#37474f
    style OUT fill:#f5f5f5,stroke:#546e7a,stroke-width:2px,color:#263238
    style ZARR fill:#ffffff,stroke:#90a4ae,stroke-width:2px,color:#263238
```
