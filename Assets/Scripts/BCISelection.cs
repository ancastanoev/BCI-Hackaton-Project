using Gtec.Chain.Common.Templates.Utilities;
using Gtec.UnityInterface;
using System.Collections;
using System.Collections.Generic;
using TMPro;
using UnityEngine;

public class BCISelection : MonoBehaviour
{
    [Header("UI")]
    public TMP_Text selectionLabel;

    public void OnClassificationSelection(ERPPipeline erpPipeline, ClassSelection classSelection)
    {
        string selected = classSelection.Class.ToString();
        Debug.Log("ClassSelection: " + selected);

        if (selectionLabel != null)
            selectionLabel.text = "Selected: " + selected;
    }
}