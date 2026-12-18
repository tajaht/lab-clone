import type {
  RunDatasetResponse,
  RunDatasetVariableResponse,
  RunSummaryResponse,
} from "@/lib/api/contracts";


export interface PersistedAFMTopographyCell {
  cellIndex: number;
  rowIndex: number;
  columnIndex: number;

  xPositionMicrometers: number;
  yPositionMicrometers: number;

  trueHeightNanometers: number;
  measuredHeightNanometers: number;
  heightErrorNanometers: number;

  effectiveElasticModulusGigapascals: number;
  adhesionEnergyJoulesPerSquareMeter: number;

  tipSampleForceNanonewtons: number;
  cantileverDeflectionNanometers: number;
  feedbackErrorNanonewtons: number;

  actualScannerZNanometers: number;
  requestedScannerZNanometers: number;
  commandedScannerZNanometers: number;

  hwm003WorldXMicrometers: number;
  hwm003WorldYMicrometers: number;
  hwm003WorldZMicrometers: number;
}


export interface PersistedAFMValidationMetrics {
  rowRelativeHeightRootMeanSquareErrorNanometers:
    number;

  rowRelativeHeightMeanAbsoluteErrorNanometers:
    number;

  correlationCoefficient: number;

  maximumTrackingErrorNanometers: number;

  meanAbsoluteFeedbackErrorNanonewtons:
    number;
}


export interface PersistedAFMSurfaceMorphologyMetrics {
  arithmeticMeanHeightNanometers: number;
  rootMeanSquareHeightNanometers: number;
  maximumHeightRangeNanometers: number;
  developedInterfacialAreaRatioPercent:
    number;
}


export interface PersistedAFMRunPresentation {
  runIdentifier: string;
  experimentIdentifier: string;
  componentIdentifier: string;
  capabilityName: string;

  scanWidthMicrometers: number;
  scanHeightMicrometers: number;

  scanWidthPixelCount: number;
  scanHeightPixelCount: number;

  xCoordinatesMicrometers: number[];
  yCoordinatesMicrometers: number[];

  trueHeightNanometers: number[][];
  measuredHeightNanometers: number[][];
  heightErrorNanometers: number[][];

  effectiveElasticModulusGigapascals:
    number[][];

  adhesionEnergyJoulesPerSquareMeter:
    number[][];

  tipSampleForceNanonewtons: number[];
  cantileverDeflectionNanometers: number[];
  feedbackErrorNanonewtons: number[];

  validationMetrics:
    PersistedAFMValidationMetrics;

  surfaceMorphologyMetrics:
    PersistedAFMSurfaceMorphologyMetrics;

  meanEffectiveElasticModulusGigapascals:
    number;

  meanAdhesionEnergyJoulesPerSquareMeter:
    number;

  topographyCells:
    PersistedAFMTopographyCell[];

  forceSetpointNanonewtons:
    number | null;

  pixelDwellTimeMilliseconds:
    number | null;

  nominalXScanSpeedMicrometersPerSecond:
    number | null;

  contactModel: string;
  cantileverModel: string;
  scannerModel: string;
  rasterExecutionMode: string;

  apparatusCouplingMode: string;
  mechanicalSampleSupportBodyIdentifier:
    string;

  sampleFrameAttachment: string;
}


export function buildPersistedAFMRunPresentation(
  runSummary: RunSummaryResponse,
  runDataset: RunDatasetResponse,
): PersistedAFMRunPresentation {
  const xCoordinatesMeters =
    readOneDimensionalNumericValues(
      runDataset.coordinates.x,
      "x",
    );

  const yCoordinatesMeters =
    readOneDimensionalNumericValues(
      runDataset.coordinates.y,
      "y",
    );

  const trueHeightMeters =
    readTwoDimensionalNumericVariable(
      runDataset,
      "true_row_relative_surface_height_meters",
    );

  const measuredHeightMeters =
    readTwoDimensionalNumericVariable(
      runDataset,
      "measured_row_relative_surface_height_meters",
    );

  const effectiveElasticModulusPascals =
    readTwoDimensionalNumericVariable(
      runDataset,
      "effective_elastic_modulus_pascals",
    );

  const adhesionEnergyJoulesPerSquareMeter =
    readTwoDimensionalNumericVariable(
      runDataset,
      "sample_adhesion_energy_joules_per_square_meter",
    );

  const tipSampleForceNewtons =
    readTwoDimensionalNumericVariable(
      runDataset,
      "tip_sample_force_newtons",
    );

  const cantileverDeflectionMeters =
    readTwoDimensionalNumericVariable(
      runDataset,
      "cantilever_deflection_meters",
    );

  const feedbackErrorNewtons =
    readTwoDimensionalNumericVariable(
      runDataset,
      "feedback_error_newtons",
    );

  const actualScannerZPositionMeters =
    readTwoDimensionalNumericVariable(
      runDataset,
      "actual_scanner_z_position_meters",
    );

  const requestedScannerZPositionMeters =
    readTwoDimensionalNumericVariable(
      runDataset,
      "requested_scanner_z_position_meters",
    );

  const commandedScannerZPositionMeters =
    readTwoDimensionalNumericVariable(
      runDataset,
      "commanded_scanner_z_position_meters",
    );

  const hwm003WorldXPositionMeters =
    readTwoDimensionalNumericVariable(
      runDataset,
      "hwm003_world_x_position_meters",
    );

  const hwm003WorldYPositionMeters =
    readTwoDimensionalNumericVariable(
      runDataset,
      "hwm003_world_y_position_meters",
    );

  const hwm003WorldZPositionMeters =
    readTwoDimensionalNumericVariable(
      runDataset,
      "hwm003_world_z_position_meters",
    );

  validateRasterShapesMatch(
    trueHeightMeters,
    measuredHeightMeters,
    effectiveElasticModulusPascals,
    adhesionEnergyJoulesPerSquareMeter,
    tipSampleForceNewtons,
    cantileverDeflectionMeters,
    feedbackErrorNewtons,
    actualScannerZPositionMeters,
    requestedScannerZPositionMeters,
    commandedScannerZPositionMeters,
    hwm003WorldXPositionMeters,
    hwm003WorldYPositionMeters,
    hwm003WorldZPositionMeters,
  );

  const xCoordinatesMicrometers =
    xCoordinatesMeters.map(
      (coordinateMeters) =>
        coordinateMeters * 1.0e6,
    );

  const yCoordinatesMicrometers =
    yCoordinatesMeters.map(
      (coordinateMeters) =>
        coordinateMeters * 1.0e6,
    );

  const trueHeightNanometers =
    multiplyTwoDimensionalValues(
      trueHeightMeters,
      1.0e9,
    );

  const measuredHeightNanometers =
    multiplyTwoDimensionalValues(
      measuredHeightMeters,
      1.0e9,
    );

  const heightErrorNanometers =
    subtractTwoDimensionalValues(
      measuredHeightNanometers,
      trueHeightNanometers,
    );

  const effectiveElasticModulusGigapascals =
    multiplyTwoDimensionalValues(
      effectiveElasticModulusPascals,
      1.0e-9,
    );

  const tipSampleForceNanonewtons =
    flattenTwoDimensionalValues(
      multiplyTwoDimensionalValues(
        tipSampleForceNewtons,
        1.0e9,
      ),
    );

  const cantileverDeflectionNanometers =
    flattenTwoDimensionalValues(
      multiplyTwoDimensionalValues(
        cantileverDeflectionMeters,
        1.0e9,
      ),
    );

  const feedbackErrorNanonewtons =
    flattenTwoDimensionalValues(
      multiplyTwoDimensionalValues(
        feedbackErrorNewtons,
        1.0e9,
      ),
    );

  const flattenedTrueHeightNanometers =
    flattenTwoDimensionalValues(
      trueHeightNanometers,
    );

  const flattenedMeasuredHeightNanometers =
    flattenTwoDimensionalValues(
      measuredHeightNanometers,
    );

  const flattenedHeightErrorNanometers =
    flattenTwoDimensionalValues(
      heightErrorNanometers,
    );

  const validationMetrics:
    PersistedAFMValidationMetrics = {
      rowRelativeHeightRootMeanSquareErrorNanometers:
        runSummary.metrics
          .row_relative_height_rmse_meters
        * 1.0e9,

      rowRelativeHeightMeanAbsoluteErrorNanometers:
        runSummary.metrics
          .row_relative_height_mae_meters
        * 1.0e9,

      correlationCoefficient:
        calculatePearsonCorrelationCoefficient(
          flattenedTrueHeightNanometers,
          flattenedMeasuredHeightNanometers,
        ),

      maximumTrackingErrorNanometers:
        Math.max(
          ...flattenedHeightErrorNanometers.map(
            (heightErrorNanometersValue) =>
              Math.abs(
                heightErrorNanometersValue,
              ),
          ),
        ),

      meanAbsoluteFeedbackErrorNanonewtons:
        runSummary.metrics
          .mean_absolute_feedback_error_newtons
        * 1.0e9,
    };

  const surfaceMorphologyMetrics =
    calculateSurfaceMorphologyMetrics(
      measuredHeightMeters,
      xCoordinatesMeters,
      yCoordinatesMeters,
    );

  const meanEffectiveElasticModulusGigapascals =
    calculateMean(
      flattenTwoDimensionalValues(
        effectiveElasticModulusGigapascals,
      ),
    );

  const meanAdhesionEnergyJoulesPerSquareMeter =
    calculateMean(
      flattenTwoDimensionalValues(
        adhesionEnergyJoulesPerSquareMeter,
      ),
    );

  const topographyCells =
    createPersistedAFMTopographyCells({
      xCoordinatesMicrometers,
      yCoordinatesMicrometers,

      trueHeightNanometers,
      measuredHeightNanometers,
      heightErrorNanometers,

      effectiveElasticModulusGigapascals,

      adhesionEnergyJoulesPerSquareMeter,

      tipSampleForceNewtons,
      cantileverDeflectionMeters,
      feedbackErrorNewtons,

      actualScannerZPositionMeters,
      requestedScannerZPositionMeters,
      commandedScannerZPositionMeters,

      hwm003WorldXPositionMeters,
      hwm003WorldYPositionMeters,
      hwm003WorldZPositionMeters,
    });

    const forceSetpointNewtons =
    readOptionalNumericDatasetAttribute(
        runDataset,
        "force_setpoint_newtons",
    );

    const pixelDwellTimeSeconds =
    readOptionalNumericDatasetAttribute(
        runDataset,
        "pixel_dwell_time_seconds",
    );

    const nominalXScanSpeedMetersPerSecond =
    readOptionalNumericDatasetAttribute(
        runDataset,
        "nominal_x_scan_speed_meters_per_second",
    );
  return {
    runIdentifier:
      runSummary.run_id,

    experimentIdentifier:
      runSummary.experiment_id,

    componentIdentifier:
      runSummary.component_id,

    capabilityName:
      runSummary.capability,

    scanWidthMicrometers:
      calculateCoordinateSpan(
        xCoordinatesMicrometers,
      ),

    scanHeightMicrometers:
      calculateCoordinateSpan(
        yCoordinatesMicrometers,
      ),

    scanWidthPixelCount:
      xCoordinatesMeters.length,

    scanHeightPixelCount:
      yCoordinatesMeters.length,

    xCoordinatesMicrometers,
    yCoordinatesMicrometers,

    trueHeightNanometers,
    measuredHeightNanometers,
    heightErrorNanometers,

    effectiveElasticModulusGigapascals,

    adhesionEnergyJoulesPerSquareMeter,

    tipSampleForceNanonewtons,
    cantileverDeflectionNanometers,
    feedbackErrorNanonewtons,

    validationMetrics,
    surfaceMorphologyMetrics,

    meanEffectiveElasticModulusGigapascals,

    meanAdhesionEnergyJoulesPerSquareMeter,

    topographyCells,

    forceSetpointNanonewtons:
        forceSetpointNewtons !== null
            ? forceSetpointNewtons * 1.0e9
            : null,

        pixelDwellTimeMilliseconds:
        pixelDwellTimeSeconds !== null
            ? pixelDwellTimeSeconds * 1.0e3
            : null,

        nominalXScanSpeedMicrometersPerSecond:
        nominalXScanSpeedMetersPerSecond
            !== null
            ? (
                nominalXScanSpeedMetersPerSecond
                * 1.0e6
            )
            : null,

    contactModel:
      readStringDatasetAttribute(
        runDataset,
        "contact_model",
      ),

    cantileverModel:
      readStringDatasetAttribute(
        runDataset,
        "cantilever_model",
      ),

    scannerModel:
      readStringDatasetAttribute(
        runDataset,
        "scanner_model",
      ),

    rasterExecutionMode:
      readStringDatasetAttribute(
        runDataset,
        "raster_execution_mode",
      ),

    apparatusCouplingMode:
      readStringDatasetAttribute(
        runDataset,
        "apparatus_coupling_mode",
      ),

    mechanicalSampleSupportBodyIdentifier:
      readStringDatasetAttribute(
        runDataset,
        "mechanical_sample_support_body_id",
      ),

    sampleFrameAttachment:
      readStringDatasetAttribute(
        runDataset,
        "sample_frame_attachment",
      ),
  };
}


function createPersistedAFMTopographyCells({
  xCoordinatesMicrometers,
  yCoordinatesMicrometers,

  trueHeightNanometers,
  measuredHeightNanometers,
  heightErrorNanometers,

  effectiveElasticModulusGigapascals,

  adhesionEnergyJoulesPerSquareMeter,

  tipSampleForceNewtons,
  cantileverDeflectionMeters,
  feedbackErrorNewtons,

  actualScannerZPositionMeters,
  requestedScannerZPositionMeters,
  commandedScannerZPositionMeters,

  hwm003WorldXPositionMeters,
  hwm003WorldYPositionMeters,
  hwm003WorldZPositionMeters,
}: {
  xCoordinatesMicrometers: number[];
  yCoordinatesMicrometers: number[];

  trueHeightNanometers: number[][];
  measuredHeightNanometers: number[][];
  heightErrorNanometers: number[][];

  effectiveElasticModulusGigapascals:
    number[][];

  adhesionEnergyJoulesPerSquareMeter:
    number[][];

  tipSampleForceNewtons: number[][];
  cantileverDeflectionMeters: number[][];
  feedbackErrorNewtons: number[][];

  actualScannerZPositionMeters: number[][];
  requestedScannerZPositionMeters: number[][];
  commandedScannerZPositionMeters: number[][];

  hwm003WorldXPositionMeters: number[][];
  hwm003WorldYPositionMeters: number[][];
  hwm003WorldZPositionMeters: number[][];
}): PersistedAFMTopographyCell[] {
  const topographyCells:
    PersistedAFMTopographyCell[] = [];

  for (
    let rowIndex = 0;
    rowIndex < yCoordinatesMicrometers.length;
    rowIndex += 1
  ) {
    for (
      let columnIndex = 0;
      columnIndex < xCoordinatesMicrometers.length;
      columnIndex += 1
    ) {
      topographyCells.push({
        cellIndex:
          rowIndex
          * xCoordinatesMicrometers.length
          + columnIndex,

        rowIndex,
        columnIndex,

        xPositionMicrometers:
          xCoordinatesMicrometers[
            columnIndex
          ],

        yPositionMicrometers:
          yCoordinatesMicrometers[
            rowIndex
          ],

        trueHeightNanometers:
          trueHeightNanometers[
            rowIndex
          ][columnIndex],

        measuredHeightNanometers:
          measuredHeightNanometers[
            rowIndex
          ][columnIndex],

        heightErrorNanometers:
          heightErrorNanometers[
            rowIndex
          ][columnIndex],

        effectiveElasticModulusGigapascals:
          effectiveElasticModulusGigapascals[
            rowIndex
          ][columnIndex],

        adhesionEnergyJoulesPerSquareMeter:
          adhesionEnergyJoulesPerSquareMeter[
            rowIndex
          ][columnIndex],

        tipSampleForceNanonewtons:
          tipSampleForceNewtons[
            rowIndex
          ][columnIndex]
          * 1.0e9,

        cantileverDeflectionNanometers:
          cantileverDeflectionMeters[
            rowIndex
          ][columnIndex]
          * 1.0e9,

        feedbackErrorNanonewtons:
          feedbackErrorNewtons[
            rowIndex
          ][columnIndex]
          * 1.0e9,

        actualScannerZNanometers:
          actualScannerZPositionMeters[
            rowIndex
          ][columnIndex]
          * 1.0e9,

        requestedScannerZNanometers:
          requestedScannerZPositionMeters[
            rowIndex
          ][columnIndex]
          * 1.0e9,

        commandedScannerZNanometers:
          commandedScannerZPositionMeters[
            rowIndex
          ][columnIndex]
          * 1.0e9,

        hwm003WorldXMicrometers:
          hwm003WorldXPositionMeters[
            rowIndex
          ][columnIndex]
          * 1.0e6,

        hwm003WorldYMicrometers:
          hwm003WorldYPositionMeters[
            rowIndex
          ][columnIndex]
          * 1.0e6,

        hwm003WorldZMicrometers:
          hwm003WorldZPositionMeters[
            rowIndex
          ][columnIndex]
          * 1.0e6,
      });
    }
  }

  return topographyCells;
}


function calculateSurfaceMorphologyMetrics(
  measuredHeightMeters: number[][],
  xCoordinatesMeters: number[],
  yCoordinatesMeters: number[],
): PersistedAFMSurfaceMorphologyMetrics {
  const flattenedMeasuredHeightMeters =
    flattenTwoDimensionalValues(
      measuredHeightMeters,
    );

  const meanHeightMeters =
    calculateMean(
      flattenedMeasuredHeightMeters,
    );

  const centeredHeightMeters =
    flattenedMeasuredHeightMeters.map(
      (heightMeters) =>
        heightMeters - meanHeightMeters,
    );

  const arithmeticMeanHeightMeters =
    calculateMean(
      centeredHeightMeters.map(
        (heightMeters) =>
          Math.abs(
            heightMeters,
          ),
      ),
    );

  const rootMeanSquareHeightMeters =
    Math.sqrt(
      calculateMean(
        centeredHeightMeters.map(
          (heightMeters) =>
            heightMeters ** 2,
        ),
      ),
    );

  const maximumHeightRangeMeters =
    Math.max(
      ...flattenedMeasuredHeightMeters,
    )
    - Math.min(
        ...flattenedMeasuredHeightMeters,
      );

      
  return {
    arithmeticMeanHeightNanometers:
      arithmeticMeanHeightMeters
      * 1.0e9,

    rootMeanSquareHeightNanometers:
      rootMeanSquareHeightMeters
      * 1.0e9,

    maximumHeightRangeNanometers:
      maximumHeightRangeMeters
      * 1.0e9,

    developedInterfacialAreaRatioPercent:
      calculateDevelopedInterfacialAreaRatioPercent(
        measuredHeightMeters,
        xCoordinatesMeters,
        yCoordinatesMeters,
      ),
  };
}


function calculateDevelopedInterfacialAreaRatioPercent(
  heightMeters: number[][],
  xCoordinatesMeters: number[],
  yCoordinatesMeters: number[],
): number {
  if (
    xCoordinatesMeters.length < 2
    || yCoordinatesMeters.length < 2
  ) {
    return 0;
  }

  let surfaceAreaSquareMeters = 0;

  for (
    let rowIndex = 0;
    rowIndex
      < yCoordinatesMeters.length - 1;
    rowIndex += 1
  ) {
    for (
      let columnIndex = 0;
      columnIndex
        < xCoordinatesMeters.length - 1;
      columnIndex += 1
    ) {
      const point00 = [
        xCoordinatesMeters[columnIndex],
        yCoordinatesMeters[rowIndex],
        heightMeters[
          rowIndex
        ][columnIndex],
      ] as const;

      const point10 = [
        xCoordinatesMeters[
          columnIndex + 1
        ],
        yCoordinatesMeters[rowIndex],
        heightMeters[
          rowIndex
        ][columnIndex + 1],
      ] as const;

      const point01 = [
        xCoordinatesMeters[columnIndex],
        yCoordinatesMeters[
          rowIndex + 1
        ],
        heightMeters[
          rowIndex + 1
        ][columnIndex],
      ] as const;

      const point11 = [
        xCoordinatesMeters[
          columnIndex + 1
        ],
        yCoordinatesMeters[
          rowIndex + 1
        ],
        heightMeters[
          rowIndex + 1
        ][columnIndex + 1],
      ] as const;

      surfaceAreaSquareMeters +=
        calculateTriangleArea(
          point00,
          point10,
          point11,
        );

      surfaceAreaSquareMeters +=
        calculateTriangleArea(
          point00,
          point11,
          point01,
        );
    }
  }

  const projectedAreaSquareMeters =
    Math.abs(
      (
        xCoordinatesMeters[
          xCoordinatesMeters.length - 1
        ]
        - xCoordinatesMeters[0]
      )
      * (
        yCoordinatesMeters[
          yCoordinatesMeters.length - 1
        ]
        - yCoordinatesMeters[0]
      ),
    );

  if (
    projectedAreaSquareMeters === 0
  ) {
    return 0;
  }

  return (
    (
      surfaceAreaSquareMeters
      / projectedAreaSquareMeters
      - 1
    )
    * 100
  );
}


function calculateTriangleArea(
  firstPoint: readonly [
    number,
    number,
    number,
  ],
  secondPoint: readonly [
    number,
    number,
    number,
  ],
  thirdPoint: readonly [
    number,
    number,
    number,
  ],
): number {
  const firstVector = [
    secondPoint[0] - firstPoint[0],
    secondPoint[1] - firstPoint[1],
    secondPoint[2] - firstPoint[2],
  ];

  const secondVector = [
    thirdPoint[0] - firstPoint[0],
    thirdPoint[1] - firstPoint[1],
    thirdPoint[2] - firstPoint[2],
  ];

  const crossProduct = [
    firstVector[1] * secondVector[2]
      - firstVector[2] * secondVector[1],

    firstVector[2] * secondVector[0]
      - firstVector[0] * secondVector[2],

    firstVector[0] * secondVector[1]
      - firstVector[1] * secondVector[0],
  ];

  return (
    0.5
    * Math.sqrt(
        crossProduct[0] ** 2
        + crossProduct[1] ** 2
        + crossProduct[2] ** 2,
      )
  );
}


function calculatePearsonCorrelationCoefficient(
  firstValues: number[],
  secondValues: number[],
): number {
  if (
    firstValues.length
      !== secondValues.length
    || firstValues.length === 0
  ) {
    return 0;
  }

  const firstMean =
    calculateMean(
      firstValues,
    );

  const secondMean =
    calculateMean(
      secondValues,
    );

  let covarianceNumerator = 0;
  let firstVariance = 0;
  let secondVariance = 0;

  for (
    let valueIndex = 0;
    valueIndex < firstValues.length;
    valueIndex += 1
  ) {
    const firstDeviation =
      firstValues[valueIndex]
      - firstMean;

    const secondDeviation =
      secondValues[valueIndex]
      - secondMean;

    covarianceNumerator +=
      firstDeviation
      * secondDeviation;

    firstVariance +=
      firstDeviation ** 2;

    secondVariance +=
      secondDeviation ** 2;
  }

  const denominator =
    Math.sqrt(
      firstVariance
      * secondVariance,
    );

  if (denominator === 0) {
    return 0;
  }

  return (
    covarianceNumerator
    / denominator
  );
}


function readTwoDimensionalNumericVariable(
  runDataset: RunDatasetResponse,
  variableName: string,
): number[][] {
  const datasetVariable =
    runDataset.data_variables[
      variableName
    ];

  if (!datasetVariable) {
    throw new Error(
      `Persisted run dataset is missing ${variableName}.`,
    );
  }

  return readTwoDimensionalNumericValues(
    datasetVariable,
    variableName,
  );
}


function readOneDimensionalNumericValues(
  datasetVariable:
    RunDatasetVariableResponse | undefined,
  variableName: string,
): number[] {
  if (
    !datasetVariable
    || !Array.isArray(
      datasetVariable.values,
    )
  ) {
    throw new Error(
      `${variableName} is not a one-dimensional numeric array.`,
    );
  }

  const values =
    datasetVariable.values;

  if (
    !values.every(
      (value) =>
        typeof value === "number",
    )
  ) {
    throw new Error(
      `${variableName} contains non-numeric values.`,
    );
  }

  return values as number[];
}


function readTwoDimensionalNumericValues(
  datasetVariable:
    RunDatasetVariableResponse,
  variableName: string,
): number[][] {
  if (
    !Array.isArray(
      datasetVariable.values,
    )
  ) {
    throw new Error(
      `${variableName} is not a two-dimensional numeric array.`,
    );
  }

  const rows =
    datasetVariable.values;

  if (
    !rows.every(
      (row) =>
        Array.isArray(row)
        && row.every(
          (value) =>
            typeof value === "number",
        ),
    )
  ) {
    throw new Error(
      `${variableName} contains invalid raster values.`,
    );
  }

  return rows as number[][];
}


function validateRasterShapesMatch(
  ...rasters: number[][][]
) {
  if (rasters.length === 0) {
    return;
  }

  const expectedRowCount =
    rasters[0].length;

  const expectedColumnCount =
    rasters[0][0]?.length ?? 0;

  for (
    const raster of rasters
  ) {
    if (
      raster.length
        !== expectedRowCount
      || raster.some(
        (row) =>
          row.length
          !== expectedColumnCount,
      )
    ) {
      throw new Error(
        "Persisted AFM raster channels have inconsistent shapes.",
      );
    }
  }
}


function multiplyTwoDimensionalValues(
  values: number[][],
  multiplier: number,
): number[][] {
  return values.map(
    (rowValues) =>
      rowValues.map(
        (value) =>
          value * multiplier,
      ),
  );
}


function subtractTwoDimensionalValues(
  minuendValues: number[][],
  subtrahendValues: number[][],
): number[][] {
  return minuendValues.map(
    (
      rowValues,
      rowIndex,
    ) =>
      rowValues.map(
        (
          value,
          columnIndex,
        ) =>
          value
          - subtrahendValues[
              rowIndex
            ][columnIndex],
      ),
  );
}


function flattenTwoDimensionalValues(
  values: number[][],
): number[] {
  return values.flat();
}


function calculateMean(
  values: number[],
): number {
  if (values.length === 0) {
    return 0;
  }

  return (
    values.reduce(
      (
        accumulatedValue,
        value,
      ) =>
        accumulatedValue + value,
      0,
    )
    / values.length
  );
}


function calculateCoordinateSpan(
  coordinates: number[],
): number {
  if (coordinates.length === 0) {
    return 0;
  }

  return (
    Math.max(...coordinates)
    - Math.min(...coordinates)
  );
}


function readOptionalNumericDatasetAttribute(
  runDataset: RunDatasetResponse,
  attributeName: string,
): number | null {
  const attributeValue =
    runDataset.attributes[
      attributeName
    ];

  return typeof attributeValue
    === "number"
    ? attributeValue
    : null;
}


function readStringDatasetAttribute(
  runDataset: RunDatasetResponse,
  attributeName: string,
): string {
  const attributeValue =
    runDataset.attributes[
      attributeName
    ];

  if (
    attributeValue === undefined
    || attributeValue === null
  ) {
    return "Not recorded";
  }

  return String(
    attributeValue,
  );
}