class ConfusionMatrix:
    def __init__(self, confusionMatrix : list[list[float]]):
        data_count = sum([sum(x) for x in confusionMatrix])
        self.tp = [ confusionMatrix[x][x] for x in range(len(confusionMatrix))]
        self.fp = [ sum(val)-val[idx] for idx,val in enumerate(confusionMatrix)]
        self.fn = [ sum(row)-row[idx] for idx, row in enumerate(zip(*confusionMatrix)) ]
        self.tn = [ data_count-self.tp[x]-self.fp[x]-self.fn[x] for x in range(len(confusionMatrix)) ]

        print((self.tp, self.fp))

    def getPrecision(self) -> list[float]:
        return [float(self.tp[x])/float(self.tp[x]+self.fp[x]) for x in range(len(self.tp))]

    def getRecall(self) -> list[float]:
        return [float(self.tp[x])/float(self.tp[x]+self.fn[x]) for x in range(len(self.tp))]

    def getAccuracy(self) -> list[float]:
        return [float(self.tp[x]+self.tn[x])/float(self.fp[x]+self.fn[x]+self.tp[x]+self.tn[x]) for x in range(len(self.tp))]

    def getErrorRate(self) -> list[float]:
        return [float(self.fp[x]+self.fn[x])/float(self.fp[x]+self.fn[x]+self.tp[x]+self.tn[x]) for x in range(len(self.tp))]
    
    def getF1Score(self) -> list[float]:
        precision = self.getPrecision()
        recall = self.getRecall()

        return [ float(2*precision[x]*recall[x])/float(precision[x]+recall[x]) for x in range(len(precision)) ]
