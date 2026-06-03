using Gtec.Chain.Common.Templates.Utilities;
using Gtec.UnityInterface;
using UnityEngine;
using static Gtec.Chain.Common.Templates.DataAcquisitionUnit.DataAcquisitionUnit;

public class TrainingVisibilityManager : MonoBehaviour
{
    public GameObject[] trainingBalls; // drag Ball1, Ball2, Ball3, Ball4 here
    public GameObject testBall;        // drag BallTest here

    void Start()
    {
        ERPParadigmUI paradigmUI = FindObjectOfType<ERPParadigmUI>();
        if (paradigmUI != null)
        {
            paradigmUI.OnStartParadigm.AddListener(OnTrainingStarted);
            paradigmUI.OnStopParadigm.AddListener(OnTrainingStopped);
        }

        ERPPipeline pipeline = FindObjectOfType<ERPPipeline>();
        if (pipeline != null)
            pipeline.OnCalibrationResult.AddListener(OnCalibrationResult);
    }

    private void OnTrainingStarted(ParadigmMode mode)
    {
        if (mode == ParadigmMode.Training)
            SetBallsVisible(false);
    }

    private void OnTrainingStopped()
    {
        SetBallsVisible(true);
    }

    private void OnCalibrationResult(ERPParadigm paradigm, CalibrationResult result)
    {
        if (result != null &&
           (result.CalibrationQuality == CalibrationQuality.Good ||
            result.CalibrationQuality == CalibrationQuality.Ok))
        {
            SetBallsVisible(true);

            if (testBall != null)
                foreach (Renderer r in testBall.GetComponentsInChildren<Renderer>())
                    r.enabled = false;
        }
    }

    private void SetBallsVisible(bool visible)
    {
        foreach (GameObject ball in trainingBalls)
        {
            if (ball == null) continue;
            foreach (Renderer r in ball.GetComponentsInChildren<Renderer>())
                r.enabled = visible;
        }
    }
}
