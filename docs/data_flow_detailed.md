# Data flow (detailed)

```mermaid
flowchart TD
    %% ---------- source ----------
    SRC[("Source TIFF<br/>pixels + vendor metadata<br/>(private tags, vendor XML, Exif)")]

    %% ---------- napari reader ----------
    subgraph READER["napari-meta-tiff reader"]
        direction TB
        TF["tifffile<br/>read best series"]
        RAW["get_extra_metadata<br/>raw vendor metadata dict"]
        subgraph IMC1["imaging-metadata-converter"]
            CONV1["convert_metadata"]
            SPAT["spatial_metadata<br/>pixel size, stage position, rotation"]
            CONV1 --> SPAT
        end
        PX["get_pixel_size_um<br/>ImageJ / stated / TIFF resolution"]
        TF --> RAW
        RAW --> CONV1
        SPAT --> PX
    end

    SRC --> TF

    %% ---------- napari ----------
    subgraph NAPARI["napari viewer (run_fair.py)"]
        direction TB
        IMG["Image layer<br/>data, scale, units, axis_labels,<br/>translate, rotate<br/>layer.metadata = raw vendor dict"]
        subgraph EMP["empanada-napari"]
            INF["2D / 3D Inference widget<br/>model config, parameters"]
            MEAS["Measure Labels widget<br/>save_dir"]
        end
        LBL["Label layers<br/>panoptic: class x label_divisor + instance"]
        IMG --> INF
        INF --> LBL
    end

    TF -- "pixel data" --> IMG
    PX -- "scale / translate / rotate" --> IMG
    RAW -- "layer.metadata" --> IMG

    %% ---------- package output ----------
    ACT{{"Plugins > Package output<br/>fair_output_function"}}
    EMP -. "widget values<br/>(extract_params)" .-> ACT
    IMG --> ACT
    LBL --> ACT

    subgraph IMC2["imaging-metadata-converter"]
        CONV2["convert_metadata<br/>common imaging model (LinkML)"]
    end
    ACT -- "layer.metadata" --> CONV2

    subgraph FS["fair-segmentation"]
        direction TB
        WOZ["write_ome_zarr<br/>(ome-zarr-py: write_image, write_labels)"]
        CLS["class_info_from_params<br/>label value to class name"]
        CNT["count_measurements<br/>objects per class"]
        WCFG["workflow_config.bilayers_config<br/>run_values"]
        CLS --> WOZ
        WOZ --> CNT
    end
    ACT --> CLS
    ACT --> WOZ
    CONV2 -- "acquisition metadata<br/>(minus SourceMap)" --> WOZ
    ACT --> WCFG

    subgraph FMI["fair-metadata-integration"]
        direction TB
        ZCR["create_zarr_ro_crate<br/>isBasedOn input, acquisition,<br/>derivation, variableMeasured"]
        WY["write_yaml"]
        BC["write_bilayers_config"]
        WP["write_parameters"]
        RCR["create_ro_crate<br/>Workflow Run Crate"]
    end
    WOZ --> WY
    WOZ --> ZCR
    CNT --> ZCR
    WCFG --> BC
    WCFG --> WP
    BC --> RCR
    WP --> RCR

    %% ---------- output ----------
    subgraph OUT["output/ (RO-Crate)"]
        direction TB
        subgraph ZARR["image.ome.zarr (OME-Zarr 0.5)"]
            ZIMG["multiscale image"]
            ZLBL["labels/label name/<br/>image-label + class properties"]
            ZACQ["acquisition-metadata.yaml"]
            ZRC["ro-crate-metadata.json<br/>(store crate)"]
        end
        CFG["config.yaml<br/>Bilayers workflow"]
        PAR["parameters.yaml"]
        RRC["ro-crate-metadata.json<br/>(run crate)"]
        PRV["ro-crate-preview.html"]
    end

    WOZ --> ZIMG
    WOZ --> ZLBL
    WY --> ZACQ
    ZCR --> ZRC
    BC --> CFG
    WP --> PAR
    RCR --> RRC
    RCR --> PRV
    SRC -. "referenced by file URI<br/>(not copied)" .-> RRC
```
