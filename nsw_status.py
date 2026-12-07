"""Plain-language summaries of the NSW EPA notified-site classifications."""

STATUS_GUIDE = (
    "https://www.epa.nsw.gov.au/Your-environment/Contaminated-land/"
    "notified-and-regulated-contaminated-land"
)

STATUS_EXPLANATIONS = {
    "Regulation under CLM Act not required": (
        "The NSW Environment Protection Authority (EPA) assessed the contamination "
        "and decided the site did not need to be regulated under the Contaminated "
        "Land Management Act. This decision alone does not tell you whether the "
        "site is suitable for a particular use."
    ),
    "Under assessment": (
        "The EPA is reviewing the site to decide whether it needs to take formal action."
    ),
    "Under preliminary investigation order": (
        "The EPA has formally required more investigation so it can finish assessing the site."
    ),
    "Regulation being finalised": (
        "The EPA has decided the contamination needs formal oversight and is working "
        "out how to regulate the site."
    ),
    "Contamination currently regulated under CLM Act": (
        "The EPA is overseeing how significant contamination at this site is managed "
        "under the Contaminated Land Management Act."
    ),
    "Contamination formerly regulated under the CLM Act": (
        "The contamination was managed under the Contaminated Land Management Act. "
        "The EPA decided it no longer needed to regulate it under that law."
    ),
    "Ongoing maintenance required to manage residual contamination (CLM Act)": (
        "Some contamination remains, and the EPA requires ongoing maintenance to keep "
        "it managed under the Contaminated Land Management Act."
    ),
    "Contamination currently regulated under POEO Act": (
        "The site is currently regulated under the Protection of the Environment "
        "Operations Act, a NSW pollution law. The EPA can use this law to require cleanup."
    ),
    "Contamination formerly regulated under the POEO Act": (
        "The contamination was managed under the Protection of the Environment "
        "Operations Act. The EPA decided it no longer needed regulation."
    ),
    "Contamination being managed via the planning process (EP&A Act)": (
        "The authority responsible for planning approvals, often the local council, "
        "is overseeing how the contamination is managed through the NSW planning process."
    ),
    "Contamination was addressed via the planning process (EP&A Act)": (
        "The authority responsible for planning approvals addressed the contamination "
        "through the NSW planning process. The EPA decided it no longer needed regulation."
    ),
}
