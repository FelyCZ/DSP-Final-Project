from pprint import pp as pprint

from dsp import AccelerationData, Segment, SegmentType, Window, SegmentMask, FeatureExtractor, Spectrum
from list_utils import flattened
from plot_utils import plot_resample_preview, plot_acceleration_data, plot_segments, plot_spectra, FinalPlot


def load_data(filepath: str, matlab: bool = False) -> AccelerationData:
    if matlab:
        return AccelerationData.from_csv_matlab(filepath)
    return AccelerationData.from_csv(filepath)


def show_data_plot(data: AccelerationData):
    fig, _ = plot_acceleration_data(data)
    fig.show()


def show_resample_preview(raw: AccelerationData, res: AccelerationData):
    fig, _ = plot_resample_preview(raw, res)
    fig.show()


def show_segments_plot(segments_list: list[Segment], mask: SegmentMask):
    fig, _ = plot_segments(segments_list, mask, fig_size=(15, 7))
    fig.show()


def show_spectra(spectra: list[Spectrum]):
    fig, _ = plot_spectra(spectra)
    fig.show()


def show_features(plot: FinalPlot):
    fig, _ = plot.plot_features()
    fig.show()


if __name__ == "__main__":
    # GET INPUT
    # path = input("Enter path to CSV file [default: data/walking_2.csv]:")
    # if not path:
    #     path = "data/walking_2.csv"

    # LOAD DATA
    path = "data/walking_1.csv"
    raw_data = load_data(path)
    # show_data_plot(raw_data)

    # RESAMPLE DATA
    resampled_data = raw_data.resample()
    # show_resample_preview(raw_data, resampled_data)

    # SEGMENT DATA
    segments, segments_mask = resampled_data.segment()
    show_segments_plot(segments, segments_mask)

    # SELECT SEGMENTS & SET TYPES
    segments_flat = [segments[0], segments[7]]
    segments_down = [segments[1], segments[3]]
    segments_up = [segments[4], segments[6]]

    for segment in segments_flat:
        segment.type = SegmentType.FLAT
    for segment in segments_down:
        segment.type = SegmentType.DOWN
    for segment in segments_up:
        segment.type = SegmentType.UP


    # CREATE WINDOWS
    def windows_for(segment_list: list[Segment]):  # helper to avoid repetition
        return [s.create_windows(window_length=2.0) for s in segment_list]


    windows = flattened([windows_for(segments_flat),
                         windows_for(segments_down),
                         windows_for(segments_up)])

    # EXTRACT FEATURES
    extractor = FeatureExtractor(windows)
    # pprint(extractor.features)

    final_plot = FinalPlot(extractor.features)
    figure, ax = final_plot.plot_features()
    final_plot.add_confidence_ellipses(ax)
    figure.show()
