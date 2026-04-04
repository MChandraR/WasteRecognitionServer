matrix = [
    [
      271,
      20,
      16,
      110,
      2,
      63
    ],
    [
      6,
      363,
      1,
      78,
      56,
      90
    ],
    [
      117,
      0,
      213,
      152,
      2,
      17
    ],
    [
      1,
      4,
      10,
      329,
      2,
      64
    ],
    [
      4,
      43,
      0,
      18,
      317,
      21
    ],
    [
      3,
      9,
      2,
      26,
      3,
      94
    ]
  ]


from app.utils.ConfusionMatrix import ConfusionMatrix

matrix = ConfusionMatrix(matrix)
print(matrix.getPrecision())
print(matrix.getRecall())
print(matrix.getAccuracy())
print(matrix.getErrorRate())
print(matrix.getF1Score())