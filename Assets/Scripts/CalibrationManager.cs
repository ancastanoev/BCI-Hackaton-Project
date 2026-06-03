using Gtec.Chain.Common.Templates.Utilities;
using Gtec.UnityInterface;
using System.Collections;
using UnityEngine;
using UnityEngine.SceneManagement;
using static Gtec.Chain.Common.Templates.DataAcquisitionUnit.DataAcquisitionUnit;

public class CalibrationManager : MonoBehaviour
{
    public string mainSceneName = "main";

    public void OnCalibrationResult(ERPParadigm erpParadigm, CalibrationResult calibrationResult)
    {
        if (calibrationResult == null) return;

        Debug.Log("Calibration Quality: " + calibrationResult.CalibrationQuality.ToString());

        if (calibrationResult.CalibrationQuality == CalibrationQuality.Good ||
            calibrationResult.CalibrationQuality == CalibrationQuality.Ok)
        {
            Debug.Log("Calibration passed. Loading main scene...");
            StartCoroutine(DisconnectThenLoad(mainSceneName));
        }
    }

    private IEnumerator DisconnectThenLoad(string sceneName)
    {
        Device device = FindObjectOfType<Device>();
        if (device != null)
        {
            bool disconnected = false;
            device.OnDeviceStateChanged.AddListener(state =>
            {
                if (state == States.Disconnected)
                    disconnected = true;
            });

            device.Disconnect();

            float timeout = 5f;
            while (!disconnected && timeout > 0f)
            {
                timeout -= Time.deltaTime;
                yield return null;
            }
        }

        SceneManager.LoadScene(sceneName);
    }
}
