COMPLIANCE_RULES = {
        #<treqs-element id="81c89f38592911f193da2811a89e7a4a" type="compl.requirement">
        ### Requirements for configManagementPlan (abstractBO)
        "configurationManagementPlan": { 
            "required_fields": [
                "baseline",
                "configuration_management_strategy"
            ],
            "description": "ISO 26262-8 Clause 7.5.1"
        },
        #<treqs-link type="derivedFrom" target="a133ff18592811f1a0382811a89e7a4a" />
        #</treqs-element>

        #<treqs-element id="e98e3c29592911f1abbc2811a89e7a4a" type="compl.requirement">
        ### Requirements for changeRequest (abstractBO)
        "changeRequest": {
            "required_fields": [
                "date",
                "reason",
                "description",
                "config"
            ],
            "required_children": ["impactanalysisandchangerequestplan"],
            "description": "ISO 26262-8 Clause 8.5.2"
        },
        #<treqs-link type="derivedFrom" target="03a34fb9592911f18f822811a89e7a4a" />
        #</treqs-element>
        #<treqs-element id="f60abd0c592911f191352811a89e7a4a" type="compl.requirement">
        ### Requirements for changeRequestAnalysis (abstractBO)
        "impactAnalysisandChangerequestPlan": {
            "required_fields": [
                "changetype",
                "work_products",
                "responsibility",
                "impactanalysis",
                "schedule"
            ],
            "required_children": ["changereport"],
            "description": "ISO 26262-8 Clause 8.5.3"
        },
        #<treqs-link type="derivedFrom" target="03a34fb9592911f18f822811a89e7a4a" />
        #</treqs-element>
        "changereport": {
            "required_fields": [
                "work_products",
                "config",
                "version",
                "change_details",
                "planned_date",
            ],
            "description": "ISO 26262-8 Clause 8.4.5"
}
}