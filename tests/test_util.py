from fair_segmentation.util import folder_outputs, output_folders


def test_output_folders_of_all_widgets(tmp_path):
    widget_params = {
        'Measure Labels (empanada-napari)': {'labels_layer': None, 'export_csv': True, 'save_dir': tmp_path / 'm'},
        'Create Tiles (empanada-napari)': {'image_path': 'x.tif', 'save_directory': tmp_path / 'tiles'},
        'Export Model (empanada-napari)': {'export_path': tmp_path / 'm'},
        'Finetune (empanada-napari)': {'train_dir': tmp_path / 'train', 'model_dir': tmp_path / 'models'},
        '2D Inference (empanada-napari)': {'output_dir': '', 'outputDirectory': None},
    }
    assert output_folders(widget_params) == [str(tmp_path / 'm'), str(tmp_path / 'tiles')]


def test_folder_outputs(tmp_path):
    crate = tmp_path / 'output'
    crate.mkdir()
    for name in ('empanada_seg_2d_measurements.csv', 'ro-crate-metadata.json'):
        (crate / name).write_text('x')
    (crate / 'image.ome.zarr').mkdir()
    tiles = tmp_path / 'tiles'
    tiles.mkdir()

    outputs = folder_outputs([crate, tiles, str(crate), tmp_path / 'never written', tmp_path], crate,
                             exclude=[crate / 'image.ome.zarr', crate / 'ro-crate-metadata.json'])

    assert outputs == [str(crate / 'empanada_seg_2d_measurements.csv'), str(tiles)]


def test_crate_folder_not_written_yet(tmp_path):
    assert folder_outputs([tmp_path / 'output'], tmp_path / 'output') == []


def test_only_what_was_written_since_the_last_run(tmp_path):
    """What an earlier run left in the folders (its crate, its store, the record file it copied in, an input saved
    next to it) is not an output of this run; what the widgets wrote since is."""
    import os
    crate = tmp_path / 'output'
    store = crate / 'earlier.ome.zarr' / 'labels' / 'mito'
    store.mkdir(parents=True)
    (store / 'zarr.json').write_text('{}')
    for name in ('ro-crate-metadata.json', 'fame.json', 'input.tif', 'earlier_measurements.csv'):
        (crate / name).write_text('x')
    tiles = tmp_path / 'tiles'
    (tiles / 'old').mkdir(parents=True)
    (tiles / 'old' / 'tile.tif').write_text('x')
    untouched = tmp_path / 'untouched'
    untouched.mkdir()
    (untouched / 'tile.tif').write_text('x')
    for root, folders, files in os.walk(tmp_path):
        for name in folders + files:
            os.utime(os.path.join(root, name), (1000, 1000))
    for folder in (crate, tiles, untouched):
        os.utime(folder, (1000, 1000))

    # written by this run's widgets: a new file in the crate's folder, and one in an old subfolder of another folder
    (crate / 'mito_measurements.csv').write_text('x')
    (tiles / 'old' / 'tile2.tif').write_text('x')
    for path in (crate / 'mito_measurements.csv', tiles / 'old' / 'tile2.tif'):
        os.utime(path, (3000, 3000))

    outputs = folder_outputs([crate, tiles, untouched], crate, since=2000)

    assert outputs == [str(crate / 'mito_measurements.csv'), str(tiles)]
