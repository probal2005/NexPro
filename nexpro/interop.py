"""Explicit, optional adapters for local scientific Python libraries."""

import math
from datetime import date, datetime
from decimal import Decimal
from importlib import import_module
from io import StringIO

from nexpro.host import _exclusive_bytes, _host_path, _require_python
from nexpro.standard import _CodedError, _binary_value


_MAX_VALUES = 1_000_000


def _backend(name, extra):
    _require_python()
    try:
        return import_module(name)
    except (ImportError, OSError) as error:
        raise _CodedError("adapter_unavailable", f"Install NexPro with the [{extra}] extra for {name}.") from error


class _NumericArray:
    _nexpro_type = "numeric_array"

    def __init__(self, values):
        self.values = values


def _array_data(array):
    if not isinstance(array, _NumericArray):
        raise TypeError("Expected a numeric array from std/numpy.")
    return array.values


def _numeric_leaves(value, depth=0):
    if isinstance(value, (list, tuple)):
        if depth >= 4 or len(value) > _MAX_VALUES:
            raise ValueError("Numeric arrays support up to four dimensions and one million values.")
        for item in value:
            yield from _numeric_leaves(item, depth + 1)
    else:
        yield value


def _checked_array(np, values, dtype):
    if dtype not in ("int64", "float64", "bool"):
        raise ValueError("Choose int64, float64, or bool.")
    if not isinstance(values, (list, tuple)):
        raise TypeError("Numeric arrays require a list or tuple.")
    for index, value in enumerate(_numeric_leaves(values)):
        if index >= _MAX_VALUES:
            raise ValueError("Numeric arrays support up to one million values.")
        if dtype == "bool" and type(value) is not bool:
            raise TypeError("A bool array requires boolean values.")
        if dtype == "int64" and (type(value) is not int or not -(1 << 63) <= value < 1 << 63):
            raise ValueError("An int64 array requires signed 64-bit integers.")
        if dtype == "float64" and (type(value) not in (int, float)
                or (type(value) is int and abs(value) > 1 << 53)
                or not math.isfinite(value)):
            raise ValueError("A float64 array requires finite values and exactly representable integer inputs.")
    try:
        return np.asarray(values, dtype=dtype)
    except ValueError as error:
        raise _CodedError("invalid_shape", "Numeric arrays must be rectangular.") from error


def _array_new(values, dtype="float64"):
    np = _backend("numpy", "science")
    return _NumericArray(_checked_array(np, values, dtype))


def _array_shape(array):
    return list(_array_data(array).shape)


def _array_dtype(array):
    return str(_array_data(array).dtype)


def _array_values(array):
    return _array_data(array).tolist()


def _array_mean(array):
    np = _backend("numpy", "science")
    values = _array_data(array)
    if values.size == 0:
        raise ValueError("An empty array has no mean.")
    result = float(np.mean(values))
    if not math.isfinite(result):
        raise _CodedError("numeric_overflow", "The array mean is not finite.")
    return result


def _array_operands(left, right):
    first, second = _array_data(left), _array_data(right)
    if str(first.dtype) != str(second.dtype) or first.dtype.kind == "b":
        raise TypeError("Both arrays need the same numeric dtype.")
    return first, second


def _array_result(np, result, dtype):
    if dtype.kind == "i":
        try:
            result = result.astype(dtype)
        except OverflowError as error:
            raise _CodedError("numeric_overflow", "The result is outside int64.") from error
    elif not np.isfinite(result).all():
        raise _CodedError("numeric_overflow", "The array result is not finite.")
    return _NumericArray(result)


def _array_add(left, right):
    np = _backend("numpy", "science")
    first, second = _array_operands(left, right)
    if first.shape != second.shape:
        raise _CodedError("invalid_shape", "Addition requires matching array shapes.")
    left_values = first.astype(object) if first.dtype.kind == "i" else first
    with np.errstate(over="ignore", invalid="ignore"):
        return _array_result(np, left_values + second, first.dtype)


def _array_matmul(left, right):
    np = _backend("numpy", "science")
    first, second = _array_operands(left, right)
    if first.ndim != 2 or second.ndim != 2 or first.shape[1] != second.shape[0]:
        raise _CodedError("invalid_shape", "Matrix multiplication needs two compatible matrices.")
    output_size = first.shape[0] * second.shape[1]
    if output_size > _MAX_VALUES or output_size * first.shape[1] > 20_000_000:
        raise ValueError("Matrix multiplication exceeds the supported size.")
    left_values = first.astype(object) if first.dtype.kind == "i" else first
    with np.errstate(over="ignore", invalid="ignore"):
        return _array_result(np, left_values @ second, first.dtype)


class _DataFrame:
    _nexpro_type = "dataframe"

    def __init__(self, frame):
        self.frame = frame


def _frame_data(value):
    if not isinstance(value, _DataFrame):
        raise TypeError("Expected a dataframe from std/pandas.")
    return value.frame


def _frame_rows(data):
    pd = _backend("pandas", "science")
    if not isinstance(data, list) or len(data) > 100_000:
        raise TypeError("A dataframe requires a list of up to 100,000 dictionaries.")
    columns = {}
    for row in data:
        if not isinstance(row, dict) or any(type(key) is not str or not key for key in row):
            raise TypeError("Dataframe rows require non-empty text column names.")
        for key, value in row.items():
            if value is not None and type(value) not in (str, bool, int, float, Decimal, date):
                raise TypeError("Dataframe cells require scalars, decimals, dates, or null.")
            if isinstance(value, (float, Decimal)) and not (
                math.isfinite(value) if type(value) is float else value.is_finite()
            ):
                raise ValueError("Use null for missing data and finite numbers for numeric cells.")
            columns[key] = None
    if len(columns) * len(data) > _MAX_VALUES:
        raise ValueError("Dataframe exceeds one million cells.")
    return _DataFrame(pd.DataFrame(
        {key: pd.Series([row.get(key) for row in data], dtype=object) for key in columns},
        index=range(len(data)),
    ))


def _frame_csv(text):
    pd = _backend("pandas", "science")
    if not isinstance(text, str) or len(text) > 4_000_000:
        raise ValueError("CSV input must be text of at most four million characters.")
    import csv

    reader = csv.reader(StringIO(text.removeprefix("\ufeff")), strict=True)
    try:
        headers = next((line for line in reader if line), [])
        if not headers or any(not name for name in headers) or len(headers) != len(set(headers)):
            raise _CodedError("invalid_csv", "CSV requires unique, non-empty column names.")
        rows = []
        for row in reader:
            if not row:
                continue
            if len(row) != len(headers):
                raise _CodedError("invalid_csv", f"CSV line {reader.line_num} has the wrong number of cells.")
            rows.append(dict(zip(headers, [value if value != "" else None for value in row])))
            if len(rows) > 100_000 or len(rows) * len(headers) > _MAX_VALUES:
                raise ValueError("CSV exceeds the supported dataframe size.")
    except csv.Error as error:
        raise _CodedError("invalid_csv", str(error)) from error
    return _frame_rows(rows) if rows else _DataFrame(pd.DataFrame(columns=headers, dtype=object))


def _native_cell(pd, value):
    if value is None or pd.isna(value):
        return None
    if type(value) is datetime:
        return value.isoformat()
    item = getattr(value, "item", None)
    return item() if item is not None else value


def _frame_to_rows(data):
    pd = _backend("pandas", "science")
    return [{key: _native_cell(pd, value) for key, value in row.items()}
            for row in _frame_data(data).to_dict(orient="records")]


def _frame_to_csv(data):
    return _frame_data(data).to_csv(index=False, lineterminator="\n")


def _frame_fill(data, column, replacement):
    pd = _backend("pandas", "science")
    frame = _frame_data(data).copy()
    if column not in frame.columns:
        raise KeyError(f"Unknown column '{column}'.")
    if replacement is not None:
        replacement = _frame_rows([{"value": replacement}]).frame.at[0, "value"]
    frame[column] = pd.Series(
        [replacement if value is None or pd.isna(value) else value for value in frame[column]], dtype=object
    )
    return _DataFrame(frame)


def _frame_group_sum(data, key, field):
    pd = _backend("pandas", "science")
    frame = _frame_data(data)
    if key == field or key not in frame.columns or field not in frame.columns:
        raise ValueError("Group sum needs two distinct existing columns.")
    rows = []
    for _, entries in frame.groupby(key, sort=False, dropna=False, observed=True):
        total = None
        for item in entries[field]:
            number = _native_cell(pd, item)
            if number is None:
                continue
            if type(number) not in (int, float, Decimal):
                raise TypeError("Group sums require numeric cells.")
            total = number if total is None else _binary_value("+", total, number)
            if type(total) is float and not math.isfinite(total):
                raise _CodedError("numeric_overflow", "The group sum is not finite.")
        rows.append({key: _native_cell(pd, entries[key].iloc[0]), field: total})
    return _frame_rows(rows) if rows else _DataFrame(pd.DataFrame(columns=[key, field], dtype=object))


def _chart(kind, labels, values, name, title="", seaborn=False):
    matplotlib = _backend("matplotlib", "science")
    destination = _host_path(name)
    np = _backend("numpy", "science")
    if destination.suffix != ".png" or not isinstance(title, str) or len(title) > 200:
        raise ValueError("Provide a .png path and a text title of up to 200 characters.")
    if not isinstance(labels, list) or not 1 <= len(labels) <= 200 or any(
        not isinstance(label, str) or len(label) > 120 for label in labels
    ):
        raise ValueError("Provide one to 200 short text labels.")
    numbers = _checked_array(np, values, "float64")
    if numbers.shape != (len(labels),):
        raise _CodedError("invalid_shape", "Chart labels and values must be one-dimensional and match.")
    if kind not in ("bar", "line"):
        raise ValueError("Choose a bar or line chart.")
    if seaborn and len(set(labels)) != len(labels):
        raise ValueError("Seaborn chart labels must be unique.")

    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    with matplotlib.rc_context({"text.usetex": False, "text.parse_math": False}):
        figure = Figure(figsize=(8, 4.5), layout="constrained")
        canvas = FigureCanvasAgg(figure)
        axes = figure.subplots()
        axes.set_title(title)
        if seaborn:
            sns = _backend("seaborn", "science")
            sns.barplot(x=labels, y=numbers, ax=axes, errorbar=None)
        else:
            positions = range(len(labels))
            if kind == "line":
                axes.plot(positions, numbers, marker="o")
            else:
                axes.bar(positions, numbers)
            axes.set_xticks(positions, labels)
        if len(labels) > 6:
            axes.tick_params(axis="x", labelrotation=45)
        try:
            canvas.print_png(destination)
        except OSError as error:
            raise _CodedError("io_error", str(error)) from error
        finally:
            figure.clear()
    return name


def _chart_bar(labels, values, path, title=""):
    return _chart("bar", labels, values, path, title)


def _chart_line(labels, values, path, title=""):
    return _chart("line", labels, values, path, title)


def _seaborn_bar(labels, values, path, title=""):
    return _chart("bar", labels, values, path, title, seaborn=True)


def _features(np, value):
    if isinstance(value, _NumericArray):
        values = _array_data(value)
        if values.dtype.kind == "i" and ((values > (1 << 53)).any() or (values < -(1 << 53)).any()):
            raise ValueError("Features must convert to float64 without losing integer precision.")
        if values.dtype.kind == "b":
            raise TypeError("Model features must be numeric.")
        values = np.asarray(values, dtype="float64")
    else:
        values = _checked_array(np, value, "float64")
    if values.ndim != 2 or not 1 <= values.shape[0] <= 20_000 or not 1 <= values.shape[1] <= 128 or values.size > 200_000:
        raise _CodedError("invalid_shape", "Features need a non-empty rectangular matrix of at most 200,000 cells and 128 columns.")
    return values


def _targets(np, value, count, classification=False):
    if classification:
        if not isinstance(value, list) or len(value) != count or any(type(label) is not int for label in value):
            raise TypeError("Classification needs one integer label per row.")
        return value
    values = _checked_array(np, value, "float64")
    if values.shape != (count,):
        raise _CodedError("invalid_shape", "Targets need one numeric value per row.")
    return values


def _stats_ols(features, targets):
    sm = _backend("statsmodels.api", "science")
    np = _backend("numpy", "science")
    x = _features(np, features)
    y = _targets(np, targets, len(x))
    design = sm.add_constant(x, has_constant="add")
    if len(design) <= design.shape[1] or np.linalg.matrix_rank(design) != design.shape[1]:
        raise ValueError("OLS needs more observations than coefficients and a full-rank design.")
    fitted = sm.OLS(y, design).fit()

    def finite(value):
        return float(value) if math.isfinite(value) else None

    with np.errstate(divide="ignore", invalid="ignore"):
        return {"intercept": finite(fitted.params[0]),
                "coefficients": [finite(value) for value in fitted.params[1:]],
                "r_squared": finite(fitted.rsquared),
                "p_values": [finite(value) for value in fitted.pvalues]}


class _AnalyticsModel:
    _nexpro_type = "model"

    def __init__(self, backend, predictor, width, labels=None):
        self.backend = backend
        self.predictor = predictor
        self.width = width
        self.labels = labels


def _seed(value):
    if type(value) is not int or not 0 <= value <= 2147483647:
        raise ValueError("Use a seed from 0 to 2147483647.")
    return value


def _fit_estimator(backend, features, targets, task="regression", seed=0):
    np = _backend("numpy", "science")
    if task not in ("regression", "classification"):
        raise ValueError("Choose regression or classification.")
    seed = _seed(seed)
    x = _features(np, features)
    if len(x) < 2:
        raise ValueError("Training requires at least two rows.")
    classification = task == "classification"
    y = _targets(np, targets, len(x), classification)
    labels = None
    if classification:
        labels = sorted(set(y))
        if not 2 <= len(labels) <= 100:
            raise ValueError("Classification requires two to 100 distinct labels.")
        ids = {label: index for index, label in enumerate(labels)}
        y = [ids[label] for label in y]

    if backend == "sklearn":
        family = _backend("sklearn.linear_model", "ml")
        estimator = family.LogisticRegression(max_iter=500, random_state=seed) if classification else family.LinearRegression()
    elif backend == "xgboost":
        family = _backend("xgboost", "boost")
        constructor = family.XGBClassifier if classification else family.XGBRegressor
        estimator = constructor(n_estimators=32, max_depth=3, n_jobs=1, random_state=seed, tree_method="hist")
    else:
        family = _backend("lightgbm", "boost")
        constructor = family.LGBMClassifier if classification else family.LGBMRegressor
        estimator = constructor(n_estimators=32, max_depth=3, num_leaves=8, min_child_samples=1,
                                n_jobs=1, random_state=seed, verbosity=-1)

    try:
        estimator.fit(x, y)
    except Exception as error:
        raise _CodedError("training_error", str(error)) from error

    def predict(values):
        if backend == "lightgbm":
            guessed = estimator.booster_.predict(values)
            if classification:
                return np.argmax(guessed, axis=1) if guessed.ndim == 2 else (guessed > 0.5).astype(int)
            return guessed
        return estimator.predict(values)

    return _AnalyticsModel(backend, predict, x.shape[1], labels)


def _sklearn_fit(features, targets, task="regression", seed=0):
    return _fit_estimator("sklearn", features, targets, task, seed)


def _xgboost_fit(features, targets, task="regression", seed=0):
    return _fit_estimator("xgboost", features, targets, task, seed)


def _lightgbm_fit(features, targets, task="regression", seed=0):
    return _fit_estimator("lightgbm", features, targets, task, seed)


def _model_predict(model, features):
    np = _backend("numpy", "science")
    if not isinstance(model, _AnalyticsModel):
        raise TypeError("Expected a trained model.")
    x = _features(np, features)
    if x.shape[1] != model.width:
        raise _CodedError("invalid_shape", f"The model expects {model.width} feature columns.")
    try:
        values = np.asarray(model.predictor(x)).reshape(-1)
    except Exception as error:
        raise _CodedError("prediction_error", str(error)) from error
    if values.shape != (len(x),) or not np.isfinite(values).all():
        raise _CodedError("prediction_error", "The model produced invalid predictions.")
    if model.labels is not None:
        return [model.labels[int(value)] for value in values]
    return [float(value) for value in values]


def _model_score(model, features, targets):
    np = _backend("numpy", "science")
    actual = _model_predict(model, features)
    y = _targets(np, targets, len(actual), model.labels is not None)
    if model.labels is not None:
        return {"accuracy": sum(a == b for a, b in zip(actual, y)) / len(actual)}
    metrics = _backend("sklearn.metrics", "ml") if model.backend == "sklearn" else None
    if metrics is not None:
        error = float(metrics.mean_absolute_error(y, actual))
    else:
        with np.errstate(over="ignore", invalid="ignore"):
            error = float(np.mean(np.abs(y - actual)))
    if not math.isfinite(error):
        raise _CodedError("numeric_overflow", "The prediction error is not finite.")
    return {"mean_absolute_error": error}


def _deep_data(features, targets, epochs, seed):
    np = _backend("numpy", "science")
    _seed(seed)
    if type(epochs) is not int or not 1 <= epochs <= 500:
        raise ValueError("Choose one to 500 training epochs.")
    x = _features(np, features)
    y = _targets(np, targets, len(x)).reshape(-1, 1)
    if not 2 <= len(x) <= 2000:
        raise ValueError("The dense adapter supports two to 2,000 training rows.")
    if max(float(np.max(np.abs(x))), float(np.max(np.abs(y)))) > 1_000_000:
        raise ValueError("Scale dense training values to magnitudes of at most one million.")
    means, scales = x.mean(axis=0), x.std(axis=0)
    scales[scales == 0] = 1
    target_mean, target_scale = y.mean(), y.std() or 1
    return x, y, means, scales, target_mean, target_scale


def _tensorflow_fit(features, targets, epochs=100, seed=0):
    tf = _backend("tensorflow", "tensorflow")
    x, y, means, scales, target_mean, target_scale = _deep_data(features, targets, epochs, seed)
    try:
        with tf.device("/CPU:0"):
            model = tf.keras.Sequential([
                tf.keras.Input(shape=(x.shape[1],)),
                tf.keras.layers.Dense(16, activation="tanh", kernel_initializer=tf.keras.initializers.GlorotUniform(seed=seed)),
                tf.keras.layers.Dense(1, kernel_initializer=tf.keras.initializers.GlorotUniform(seed=seed + 1)),
            ])
            optimizer = tf.keras.optimizers.Adam(0.02)
            x_train = tf.convert_to_tensor((x - means) / scales, dtype=tf.float32)
            y_train = tf.convert_to_tensor((y - target_mean) / target_scale, dtype=tf.float32)
            for _ in range(epochs):
                with tf.GradientTape() as tape:
                    loss = tf.reduce_mean(tf.square(model(x_train, training=True) - y_train))
                gradients = tape.gradient(loss, model.trainable_variables)
                optimizer.apply_gradients(zip(gradients, model.trainable_variables))
    except Exception as error:
        raise _CodedError("training_error", str(error)) from error

    def predict(values):
        with tf.device("/CPU:0"):
            normalized = tf.convert_to_tensor((values - means) / scales, dtype=tf.float32)
            return model(normalized, training=False).numpy() * target_scale + target_mean

    return _AnalyticsModel("tensorflow", predict, x.shape[1])


def _torch_fit(features, targets, epochs=100, seed=0):
    torch = _backend("torch", "torch")
    x, y, means, scales, target_mean, target_scale = _deep_data(features, targets, epochs, seed)
    try:
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(seed)
            model = torch.nn.Sequential(
                torch.nn.Linear(x.shape[1], 16, device="cpu"), torch.nn.Tanh(),
                torch.nn.Linear(16, 1, device="cpu"),
            )
        optimizer = torch.optim.Adam(model.parameters(), lr=0.02)
        x_train = torch.as_tensor((x - means) / scales, dtype=torch.float32, device="cpu")
        y_train = torch.as_tensor((y - target_mean) / target_scale, dtype=torch.float32, device="cpu")
        for _ in range(epochs):
            optimizer.zero_grad()
            loss = (model(x_train) - y_train).square().mean()
            loss.backward()
            optimizer.step()
        model.eval()
    except Exception as error:
        raise _CodedError("training_error", str(error)) from error

    def predict(values):
        with torch.no_grad():
            normalized = torch.as_tensor((values - means) / scales, dtype=torch.float32, device="cpu")
            return model(normalized).numpy() * target_scale + target_mean

    return _AnalyticsModel("torch", predict, x.shape[1])


_MODEL_API = {"predict": _model_predict, "score": _model_score}
ANALYTICS_MODULES = {
    "std/numpy": {"array": _array_new, "shape": _array_shape, "dtype": _array_dtype, "values": _array_values,
                  "add": _array_add, "matmul": _array_matmul, "mean": _array_mean},
    "std/pandas": {"from_rows": _frame_rows, "from_csv": _frame_csv, "rows": _frame_to_rows,
                   "to_csv": _frame_to_csv, "fill_null": _frame_fill, "group_sum": _frame_group_sum},
    "std/matplotlib": {"bar": _chart_bar, "line": _chart_line},
    "std/seaborn": {"bar": _seaborn_bar},
    "std/statsmodels": {"ols": _stats_ols},
    "std/sklearn": {"fit": _sklearn_fit, **_MODEL_API},
    "std/xgboost": {"fit": _xgboost_fit, **_MODEL_API},
    "std/lightgbm": {"fit": _lightgbm_fit, **_MODEL_API},
    "std/tensorflow": {"fit": _tensorflow_fit, **_MODEL_API},
    "std/torch": {"fit": _torch_fit, **_MODEL_API},
}


def _face_detect(filename, minimum_size=24):
    """Return face rectangles in pixel coordinates from a local image."""
    cv2 = _backend("cv2", "vision")
    if type(minimum_size) is not int or not 12 <= minimum_size <= 4096:
        raise ValueError("Minimum face size must be between 12 and 4096 pixels.")
    path = _host_path(filename)
    images = _backend("PIL.Image", "vision")
    numpy = _backend("numpy", "vision")
    try:
        if path.stat().st_size > 16_777_216:
            raise _CodedError("image_too_large", "Images are limited to sixteen MiB.")
        # Pillow validates dimensions before handing the decoded image to OpenCV.
        with images.open(path) as image:
            if image.width * image.height > 16_000_000:
                raise _CodedError("image_too_large", "Images are limited to sixteen million pixels.")
            gray = numpy.asarray(image.convert("L"))
        detector = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        if detector.empty():
            raise _CodedError("adapter_unavailable", "The OpenCV face cascade is unavailable.")
        rectangles = detector.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5,
                                                minSize=(minimum_size, minimum_size))
    except images.DecompressionBombError as error:
        raise _CodedError("image_too_large", "The image exceeds the decoder limits.") from error
    except (OSError, cv2.error) as error:
        raise _CodedError("image_error", "Could not decode or analyze the image.") from error
    return [{"x": int(x), "y": int(y), "width": int(width), "height": int(height)}
            for x, y, width, height in sorted(map(tuple, rectangles), key=lambda row: (row[1], row[0]))]


ANALYTICS_MODULES["std/vision"] = {"detect_faces": _face_detect}


def _image_resize(source, destination, width, height):
    from io import BytesIO

    images = _backend("PIL.Image", "vision")
    if any(type(size) is not int or not 1 <= size <= 4096 for size in (width, height)):
        raise ValueError("Image dimensions must be between 1 and 4096.")
    path = _host_path(source)
    output = _host_path(destination)
    format_name = {".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG"}.get(output.suffix.lower())
    if format_name is None:
        raise ValueError("Output must be PNG or JPEG.")
    try:
        if path.stat().st_size > 16_777_216:
            raise _CodedError("image_too_large", "The input image exceeds sixteen MiB.")
        with images.open(path) as image:
            if image.width * image.height > 16_000_000:
                raise _CodedError("image_too_large", "The input image exceeds sixteen million pixels.")
            rendered = image.convert("RGBA" if format_name == "PNG" else "RGB")
            rendered.thumbnail((width, height), images.Resampling.LANCZOS)
            buffer = BytesIO()
            rendered.save(buffer, format_name)
        _exclusive_bytes(destination, buffer.getvalue())
    except images.DecompressionBombError as error:
        raise _CodedError("image_too_large", "The image exceeds the decoder limits.") from error
    except OSError as error:
        raise _CodedError("image_error", "Could not read or write the image.") from error
    return {"width": rendered.width, "height": rendered.height}


ANALYTICS_MODULES["std/vision"]["resize_image"] = _image_resize
