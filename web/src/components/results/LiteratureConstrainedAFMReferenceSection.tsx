"use client";

import {
  useEffect,
  useRef,
  useState,
} from "react";


interface NumericalReferenceChannel {
  display_name: string;
  unit: string;
  minimum_value: number;
  maximum_value: number;
  values: number[];
}


interface NumericalReferenceDataset {
  dataset_id: string;
  dataset_label: string;

  provenance: {
    source_archive: string;
    source_dataset: string;
    classification: string;
    note: string;
  };

  grid: {
    width_pixel_count: number;
    height_pixel_count: number;
    x_micrometers: number[];
    y_micrometers: number[];
  };

  channels: {
    height_nm: NumericalReferenceChannel;
    adhesion_nN: NumericalReferenceChannel;
    young_modulus_GPa:
      NumericalReferenceChannel;
    indentation_nm:
      NumericalReferenceChannel;
  };
}


type NumericalReferenceChannelName =
  | "height_nm"
  | "adhesion_nN"
  | "young_modulus_GPa"
  | "indentation_nm";


export function LiteratureConstrainedAFMReferenceSection() {
  const [
    numericalReferenceDataset,
    setNumericalReferenceDataset,
  ] = useState<
    NumericalReferenceDataset | null
  >(null);

  const [
    referenceLoadingError,
    setReferenceLoadingError,
  ] = useState<string | null>(
    null,
  );

  useEffect(() => {
    let isComponentMounted = true;

    async function loadNumericalReferenceDataset() {
      try {
        const response =
          await fetch(
            (
              "/demo/afm-reference/"
              + "ps-ldpe-reference.json"
            ),
            {
              cache: "force-cache",
            },
          );

        if (!response.ok) {
          throw new Error(
            (
              "Unable to load PS–LDPE "
              + "reference dataset."
            ),
          );
        }

        const loadedReferenceDataset =
          (
            await response.json()
          ) as NumericalReferenceDataset;

        if (!isComponentMounted) {
          return;
        }

        setNumericalReferenceDataset(
          loadedReferenceDataset,
        );
      } catch (
        referenceLoadFailure
      ) {
        if (!isComponentMounted) {
          return;
        }

        setReferenceLoadingError(
          referenceLoadFailure
            instanceof Error
            ? referenceLoadFailure.message
            : (
                "Unknown numerical reference "
                + "loading failure."
              ),
        );
      }
    }

    void loadNumericalReferenceDataset();

    return () => {
      isComponentMounted = false;
    };
  }, []);

  return (
    <section className="mt-6 rounded-2xl border border-[var(--panel-border)] bg-white p-5 shadow-sm">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <p className="text-[10px] font-semibold uppercase tracking-[0.14em] text-[var(--accent-strong)]">
            Literature-constrained synthetic sample
          </p>

          <h2 className="mt-1 text-sm font-semibold">
            PS–LDPE Polymer Blend
          </h2>

          <p className="mt-1 max-w-3xl text-xs leading-5 text-[var(--text-secondary)]">
            Numerical AFM surrogate fields loaded
            directly into LabClone from the
            PS–LDPE synthetic dataset. The spatial
            arrangement is synthetic rather than a
            reconstruction of a published specimen.
          </p>
        </div>

        <div className="flex flex-wrap gap-2 text-[10px]">
          <span className="rounded-full border border-[var(--panel-border)] bg-[#f8faf9] px-2.5 py-1">
            Numerical arrays
          </span>

          <span className="rounded-full border border-[var(--panel-border)] bg-[#f8faf9] px-2.5 py-1">
            320 × 320
          </span>

          <span className="rounded-full border border-[var(--panel-border)] bg-[#f8faf9] px-2.5 py-1">
            Literature constrained
          </span>
        </div>
      </div>

      {referenceLoadingError ? (
        <div className="mt-5 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-xs text-red-700">
          {referenceLoadingError}
        </div>
      ) : null}

      {!numericalReferenceDataset
      && !referenceLoadingError ? (
        <div className="mt-5 rounded-xl border border-[var(--panel-border)] bg-[#f8faf9] px-4 py-8 text-center text-xs text-[var(--text-secondary)]">
          Loading numerical PS–LDPE reference...
        </div>
      ) : null}

      {numericalReferenceDataset ? (
        <>
          <div className="mt-5 grid grid-cols-1 gap-5 xl:grid-cols-2">
            <NumericalReferenceHeatmap
              dataset={
                numericalReferenceDataset
              }
              channelName="height_nm"
            />

            <NumericalReferenceHeatmap
              dataset={
                numericalReferenceDataset
              }
              channelName="young_modulus_GPa"
            />

            <NumericalReferenceHeatmap
              dataset={
                numericalReferenceDataset
              }
              channelName="adhesion_nN"
            />

            <NumericalReferenceHeatmap
              dataset={
                numericalReferenceDataset
              }
              channelName="indentation_nm"
            />
          </div>

          <div className="mt-5 grid gap-3 text-[11px] leading-5 text-[var(--text-secondary)] lg:grid-cols-2">
            <div className="rounded-xl border border-[var(--panel-border)] bg-[#f8faf9] px-4 py-3">
              <p className="font-semibold text-[var(--text-primary)]">
                EDU-AFM relationship
              </p>

              <p className="mt-1">
                The PS–LDPE morphology class
                corresponds to the polymer-blend
                sample used by the current Track C
                EDU-AFM demonstration. These maps
                provide a higher-resolution
                numerical sample reference.
              </p>
            </div>

            <div className="rounded-xl border border-[var(--panel-border)] bg-[#f8faf9] px-4 py-3">
              <p className="font-semibold text-[var(--text-primary)]">
                Current physics boundary
              </p>

              <p className="mt-1">
                Topography and modulus can become
                direct AFMSampleState inputs in a
                later integration. Adhesion force
                and indentation shown here remain
                surrogate reference channels and
                are not claimed as outputs of the
                current Hertz-only Track C model.
              </p>
            </div>
          </div>
        </>
      ) : null}
    </section>
  );
}


function NumericalReferenceHeatmap({
  dataset,
  channelName,
}: {
  dataset: NumericalReferenceDataset;
  channelName:
    NumericalReferenceChannelName;
}) {
  const canvasReference =
    useRef<HTMLCanvasElement | null>(
      null,
    );

  const numericalChannel =
    dataset.channels[
      channelName
    ];

  const widthPixelCount =
    dataset.grid
      .width_pixel_count;

  const heightPixelCount =
    dataset.grid
      .height_pixel_count;

  const minimumXMicrometers =
    dataset.grid
      .x_micrometers[0];

  const maximumXMicrometers =
    dataset.grid
      .x_micrometers[
        dataset.grid
          .x_micrometers.length
        - 1
      ];

  const minimumYMicrometers =
    dataset.grid
      .y_micrometers[0];

  const maximumYMicrometers =
    dataset.grid
      .y_micrometers[
        dataset.grid
          .y_micrometers.length
        - 1
      ];

  useEffect(() => {
    const canvas =
      canvasReference.current;

    if (!canvas) {
      return;
    }

    canvas.width =
      widthPixelCount;

    canvas.height =
      heightPixelCount;

    const drawingContext =
      canvas.getContext(
        "2d",
      );

    if (!drawingContext) {
      return;
    }

    const rasterImageData =
      drawingContext.createImageData(
        widthPixelCount,
        heightPixelCount,
      );

    const valueRange =
      numericalChannel
        .maximum_value
      - numericalChannel
        .minimum_value;

    for (
      let sourceRowIndex = 0;
      sourceRowIndex
      < heightPixelCount;
      sourceRowIndex += 1
    ) {
      const displayedRowIndex =
        heightPixelCount
        - 1
        - sourceRowIndex;

      for (
        let columnIndex = 0;
        columnIndex
        < widthPixelCount;
        columnIndex += 1
      ) {
        const sourceValueIndex =
          sourceRowIndex
          * widthPixelCount
          + columnIndex;

        const numericalValue =
          numericalChannel
            .values[
              sourceValueIndex
            ];

        const normalizedValue =
          valueRange === 0
            ? 0.5
            : Math.max(
                0,
                Math.min(
                  1,
                  (
                    numericalValue
                    - numericalChannel
                      .minimum_value
                  )
                  / valueRange,
                ),
              );

        const [
          redChannel,
          greenChannel,
          blueChannel,
        ] =
          getReferenceChannelColor(
            normalizedValue,
            channelName,
          );

        const displayedPixelIndex =
          (
            displayedRowIndex
            * widthPixelCount
            + columnIndex
          )
          * 4;

        rasterImageData.data[
          displayedPixelIndex
        ] = redChannel;

        rasterImageData.data[
          displayedPixelIndex + 1
        ] = greenChannel;

        rasterImageData.data[
          displayedPixelIndex + 2
        ] = blueChannel;

        rasterImageData.data[
          displayedPixelIndex + 3
        ] = 255;
      }
    }

    drawingContext.putImageData(
      rasterImageData,
      0,
      0,
    );
  }, [
    channelName,
    heightPixelCount,
    numericalChannel,
    widthPixelCount,
  ]);

  return (
    <article className="rounded-xl border border-[var(--panel-border)] bg-[#f8faf9] p-4">
      <div className="flex items-start justify-between gap-3">
        <div>
          <h3 className="text-sm font-semibold">
            {
              numericalChannel
                .display_name
            }
          </h3>

          <p className="mt-1 text-[10px] text-[var(--text-tertiary)]">
            Synthetic numerical reference field
          </p>
        </div>

        <span className="rounded-full border border-[var(--panel-border)] bg-white px-2 py-1 text-[9px] text-[var(--text-secondary)]">
          {
            numericalChannel
              .unit
          }
        </span>
      </div>

      <div className="mt-4 grid grid-cols-[36px_minmax(0,1fr)] gap-2">
        <div className="flex flex-col items-end justify-between py-1 text-[9px] text-[var(--text-tertiary)]">
          <span>
            {
              maximumYMicrometers
                .toFixed(1)
            }
          </span>

          <span className="-rotate-90 whitespace-nowrap">
            Y (µm)
          </span>

          <span>
            {
              minimumYMicrometers
                .toFixed(1)
            }
          </span>
        </div>

        <div>
          <div
            className="relative overflow-hidden rounded-lg border border-[var(--panel-border)] bg-white"
            style={{
              aspectRatio: "1 / 1",
            }}
          >
            <canvas
              ref={
                canvasReference
              }
              className="absolute inset-0 h-full w-full"
              style={{
                imageRendering:
                  "auto",
              }}
            />
          </div>

          <div className="mt-1.5 flex justify-between text-[9px] text-[var(--text-tertiary)]">
            <span>
              {
                minimumXMicrometers
                  .toFixed(1)
              }
            </span>

            <span>
              X (µm)
            </span>

            <span>
              {
                maximumXMicrometers
                  .toFixed(1)
              }
            </span>
          </div>
        </div>
      </div>

      <div className="mt-3 flex items-center gap-2 text-[9px] text-[var(--text-tertiary)]">
        <span>
          {
            numericalChannel
              .minimum_value
              .toFixed(2)
          }
        </span>

        <div
          className="h-2 flex-1 rounded-full border border-black/5"
          style={{
            background:
              getReferenceChannelGradient(
                channelName,
              ),
          }}
        />

        <span>
          {
            numericalChannel
              .maximum_value
              .toFixed(2)
          }
        </span>

        <span>
          {
            numericalChannel
              .unit
          }
        </span>
      </div>
    </article>
  );
}


function getReferenceChannelColor(
  normalizedValue: number,
  channelName:
    NumericalReferenceChannelName,
): [number, number, number] {
  if (
    channelName
    === "height_nm"
  ) {
    return interpolatePalette(
      normalizedValue,
      [
        [18, 5, 3],
        [105, 17, 8],
        [229, 98, 15],
        [255, 218, 83],
        [255, 251, 218],
      ],
    );
  }

  if (
    channelName
    === "young_modulus_GPa"
  ) {
    return interpolatePalette(
      normalizedValue,
      [
        [68, 1, 84],
        [59, 82, 139],
        [33, 145, 140],
        [94, 201, 98],
        [253, 231, 37],
      ],
    );
  }

  if (
    channelName
    === "adhesion_nN"
  ) {
    return interpolatePalette(
      normalizedValue,
      [
        [16, 8, 53],
        [91, 31, 107],
        [181, 54, 122],
        [241, 118, 96],
        [252, 224, 170],
      ],
    );
  }

  return interpolatePalette(
    normalizedValue,
    [
      [9, 39, 89],
      [27, 91, 133],
      [86, 122, 137],
      [183, 163, 105],
      [250, 213, 72],
    ],
  );
}


function interpolatePalette(
  normalizedValue: number,
  palette: Array<
    [number, number, number]
  >,
): [number, number, number] {
  const scaledPalettePosition =
    normalizedValue
    * (
      palette.length
      - 1
    );

  const lowerPaletteIndex =
    Math.floor(
      scaledPalettePosition,
    );

  const upperPaletteIndex =
    Math.min(
      palette.length - 1,
      lowerPaletteIndex + 1,
    );

  const interpolationFraction =
    scaledPalettePosition
    - lowerPaletteIndex;

  const lowerColor =
    palette[
      lowerPaletteIndex
    ];

  const upperColor =
    palette[
      upperPaletteIndex
    ];

  return [
    Math.round(
      lowerColor[0]
      + (
        upperColor[0]
        - lowerColor[0]
      )
      * interpolationFraction,
    ),

    Math.round(
      lowerColor[1]
      + (
        upperColor[1]
        - lowerColor[1]
      )
      * interpolationFraction,
    ),

    Math.round(
      lowerColor[2]
      + (
        upperColor[2]
        - lowerColor[2]
      )
      * interpolationFraction,
    ),
  ];
}


function getReferenceChannelGradient(
  channelName:
    NumericalReferenceChannelName,
): string {
  if (
    channelName
    === "height_nm"
  ) {
    return (
      "linear-gradient("
      + "90deg, "
      + "rgb(18 5 3), "
      + "rgb(229 98 15), "
      + "rgb(255 251 218)"
      + ")"
    );
  }

  if (
    channelName
    === "young_modulus_GPa"
  ) {
    return (
      "linear-gradient("
      + "90deg, "
      + "rgb(68 1 84), "
      + "rgb(33 145 140), "
      + "rgb(253 231 37)"
      + ")"
    );
  }

  if (
    channelName
    === "adhesion_nN"
  ) {
    return (
      "linear-gradient("
      + "90deg, "
      + "rgb(16 8 53), "
      + "rgb(181 54 122), "
      + "rgb(252 224 170)"
      + ")"
    );
  }

  return (
    "linear-gradient("
    + "90deg, "
    + "rgb(9 39 89), "
    + "rgb(86 122 137), "
    + "rgb(250 213 72)"
    + ")"
  );
}