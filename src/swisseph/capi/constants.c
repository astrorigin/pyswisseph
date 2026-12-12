/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

enum capi_constant_type {
    CAPI_CONSTANT_INT,
    CAPI_CONSTANT_FLOAT,
    CAPI_CONSTANT_STRING,
};

struct capi_constant {
    const char *name;
    enum capi_constant_type type;
    union {
        long integer;
        double real;
        const char *string;
    } value;
    const char *doc;
};

#define CONST_INT(symbol, doc) \
    {#symbol, CAPI_CONSTANT_INT, {.integer = (symbol)}, (doc)}
#define CONST_FLOAT(symbol, doc) \
    {#symbol, CAPI_CONSTANT_FLOAT, {.real = (symbol)}, (doc)}
#define CONST_STRING(symbol, doc) \
    {#symbol, CAPI_CONSTANT_STRING, {.string = (symbol)}, (doc)}

static const struct capi_constant capi_constants[] = {
    CONST_INT(NSE_MODELS,
        "Number of slots in the native astronomical model settings."),
    CONST_INT(SE3_DE_NUMBER,
        "JPL DE number designated by the native header for Swiss Ephemeris\n"
        "3."),
    CONST_INT(SEFLG_ASTROMETRIC,
        "Keep light-time correction but omit aberration and gravitational\n"
        "deflection."),
    CONST_INT(SEFLG_BARYCTR,
        "Calculate positions relative to the solar system barycenter."),
    CONST_INT(SEFLG_CENTER_BODY,
        "Use a planet's body center rather than its planetary system\n"
        "barycenter."),
    CONST_INT(SEFLG_DEFAULTEPH,
        "Ephemeris selected when no ephemeris flag is supplied, currently\n"
        "``SEFLG_SWIEPH``."),
    CONST_INT(SEFLG_DPSIDEPS_1980,
        "Alias for ``SEFLG_JPLHOR``, which uses IAU 1980 Earth orientation\n"
        "corrections."),
    CONST_INT(SEFLG_EQUATORIAL,
        "Return equatorial coordinates rather than ecliptic coordinates."),
    CONST_INT(SEFLG_HELCTR,
        "Calculate positions relative to the center of the Sun."),
    CONST_INT(SEFLG_ICRS,
        "Return coordinates in the International Celestial Reference\n"
        "System."),
    CONST_INT(SEFLG_J2000,
        "Refer the coordinates to the mean equinox of J2000."),
    CONST_INT(SEFLG_JPLEPH,
        "Request calculations from a binary JPL ephemeris file."),
    CONST_INT(SEFLG_JPLHOR,
        "Request JPL Horizons emulation with Earth orientation data and a\n"
        "binary JPL file."),
    CONST_INT(SEFLG_JPLHOR_APPROX,
        "Request approximate JPL Horizons emulation with a binary JPL\n"
        "file."),
    CONST_INT(SEFLG_MOSEPH,
        "Request the built-in analytical Moshier ephemeris."),
    CONST_INT(SEFLG_NOABERR, "Omit annual aberration of light."),
    CONST_INT(SEFLG_NOGDEFL, "Omit gravitational light deflection."),
    CONST_INT(SEFLG_NONUT, "Omit nutation and use the mean equinox of date."),
    CONST_INT(SEFLG_ORBEL_AA,
        "Select Astronomical Almanac mode for orbital elements. Shares the\n"
        "``SEFLG_TOPOCTR`` bit in this context."),
    CONST_INT(SEFLG_RADIANS,
        "Return angles in radians and angular speeds in radians per day."),
    CONST_INT(SEFLG_SIDEREAL,
        "Use the sidereal mode configured with ``set_sid_mode()``."),
    CONST_INT(SEFLG_SPEED,
        "Include all three components of motion in the result."),
    CONST_INT(SEFLG_SPEED3,
        "Estimate speed from three positions. Prefer ``SEFLG_SPEED`` for\n"
        "accuracy."),
    CONST_INT(SEFLG_SWIEPH,
        "Request calculations from compressed Swiss Ephemeris files."),
    CONST_INT(SEFLG_TEST_PLMOON,
        "Native diagnostic flag combination for testing raw planetary moon\n"
        "files."),
    CONST_INT(SEFLG_TOPOCTR,
        "Calculate positions for the observer configured with\n"
        "``set_topo()``."),
    CONST_INT(SEFLG_TROPICAL,
        "Zero-valued flag for the default tropical coordinate mode."),
    CONST_INT(SEFLG_TRUEPOS,
        "Return geometric positions without the light-time correction."),
    CONST_INT(SEFLG_XYZ,
        "Return Cartesian coordinates rather than polar coordinates."),
    CONST_INT(SEMOD_BIAS_DEFAULT,
        "Default reference frame bias correction, currently IAU 2006."),
    CONST_INT(SEMOD_BIAS_IAU2000,
        "Apply the IAU 2000 reference frame bias correction."),
    CONST_INT(SEMOD_BIAS_IAU2006,
        "Apply the IAU 2006 reference frame bias correction."),
    CONST_INT(SEMOD_BIAS_NONE, "Omit the reference frame bias correction."),
    CONST_INT(SEMOD_DELTAT_DEFAULT,
        "Default Delta T model, currently the 2020 addendum."),
    CONST_INT(SEMOD_DELTAT_ESPENAK_MEEUS_2006,
        "Select the Espenak and Meeus 2006 Delta T model."),
    CONST_INT(SEMOD_DELTAT_STEPHENSON_1997,
        "Select the Stephenson 1997 Delta T model."),
    CONST_INT(SEMOD_DELTAT_STEPHENSON_ETC_2016,
        "Select the Stephenson, Morrison, and Hohenkerk 2016 Delta T\n"
        "model."),
    CONST_INT(SEMOD_DELTAT_STEPHENSON_ETC_2020,
        "Select the Delta T model based on the 2020 addendum."),
    CONST_INT(SEMOD_DELTAT_STEPHENSON_MORRISON_1984,
        "Select the Stephenson and Morrison 1984 Delta T model."),
    CONST_INT(SEMOD_DELTAT_STEPHENSON_MORRISON_2004,
        "Select the Stephenson and Morrison 2004 Delta T model."),
    CONST_INT(SEMOD_JPLHORA_1,
        "Approximate Horizons with modern precession and nutation and\n"
        "extra frame bias corrections."),
    CONST_INT(SEMOD_JPLHORA_2,
        "Approximate Horizons by adding bias offsets to nutation instead\n"
        "of applying a frame bias matrix."),
    CONST_INT(SEMOD_JPLHORA_3,
        "Approximate Horizons with a separate treatment for dates before\n"
        "1962."),
    CONST_INT(SEMOD_JPLHORA_DEFAULT,
        "Default approximate JPL Horizons method, currently method 3."),
    CONST_INT(SEMOD_JPLHOR_DEFAULT,
        "Default direct Horizons emulation method, currently long\n"
        "agreement."),
    CONST_INT(SEMOD_JPLHOR_LONG_AGREEMENT,
        "Emulate Horizons outside the measured Earth orientation interval\n"
        "using endpoint values."),
    CONST_INT(SEMOD_NBIAS, "Native count of reference frame bias models."),
    CONST_INT(SEMOD_NDELTAT, "Native count of Delta T models."),
    CONST_INT(SEMOD_NJPLHOR,
        "Native count constant for direct JPL Horizons emulation methods."),
    CONST_INT(SEMOD_NJPLHORA,
        "Native count of approximate JPL Horizons methods."),
    CONST_INT(SEMOD_NNUT, "Native count of nutation models."),
    CONST_INT(SEMOD_NPREC, "Native count of precession models."),
    CONST_INT(SEMOD_NSIDT, "Native count of sidereal time models."),
    CONST_INT(SEMOD_NUT_DEFAULT,
        "Default nutation model, currently IAU 2000B."),
    CONST_INT(SEMOD_NUT_IAU_1980, "Select the IAU 1980 nutation model."),
    CONST_INT(SEMOD_NUT_IAU_2000A, "Select the full IAU 2000A nutation model."),
    CONST_INT(SEMOD_NUT_IAU_2000B,
        "Select the truncated IAU 2000B nutation model."),
    CONST_INT(SEMOD_NUT_IAU_CORR_1987,
        "Select IAU 1980 nutation with Herring's 1987 corrections."),
    CONST_INT(SEMOD_NUT_WOOLARD, "Select Woolard's nutation model."),
    CONST_INT(SEMOD_PREC_BRETAGNON_2003,
        "Select Bretagnon's 2003 precession model."),
    CONST_INT(SEMOD_PREC_DEFAULT,
        "Default long-term precession model, currently Vondrak 2011."),
    CONST_INT(SEMOD_PREC_DEFAULT_SHORT,
        "Default short-term precession model, currently Vondrak 2011."),
    CONST_INT(SEMOD_PREC_IAU_1976, "Select the IAU 1976 precession model."),
    CONST_INT(SEMOD_PREC_IAU_2000, "Select the IAU 2000 precession model."),
    CONST_INT(SEMOD_PREC_IAU_2006, "Select the IAU 2006 precession model."),
    CONST_INT(SEMOD_PREC_LASKAR_1986, "Select Laskar's 1986 precession model."),
    CONST_INT(SEMOD_PREC_NEWCOMB, "Select Newcomb's precession model."),
    CONST_INT(SEMOD_PREC_OWEN_1990, "Select Owen's 1990 precession model."),
    CONST_INT(SEMOD_PREC_SIMON_1994,
        "Select the Simon et al. 1994 precession model."),
    CONST_INT(SEMOD_PREC_VONDRAK_2011,
        "Select the Vondrak et al. 2011 precession model."),
    CONST_INT(SEMOD_PREC_WILLIAMS_1994,
        "Select Williams's 1994 precession model."),
    CONST_INT(SEMOD_PREC_WILL_EPS_LASK,
        "Select Williams precession with Laskar obliquity."),
    CONST_INT(SEMOD_SIDT_DEFAULT,
        "Default sidereal time model, currently the long-term model."),
    CONST_INT(SEMOD_SIDT_IAU_1976, "Select the IAU 1976 sidereal time model."),
    CONST_INT(SEMOD_SIDT_IAU_2006, "Select the IAU 2006 sidereal time model."),
    CONST_INT(SEMOD_SIDT_IERS_CONV_2010,
        "Select the sidereal time model from the IERS 2010 Conventions."),
    CONST_INT(SEMOD_SIDT_LONGTERM,
        "Select the sidereal time model with a long-term extension."),
    CONST_INT(SE_ACRONYCHAL_RISING,
        "Event code for acronychal rising, near sunset. Native support\n"
        "depends on the function."),
    CONST_INT(SE_ACRONYCHAL_SETTING,
        "Event code for acronychal setting, near sunrise. Native support\n"
        "depends on the function."),
    CONST_INT(SE_ADMETOS, "Body identifier for the Uranian object Admetos."),
    CONST_INT(SE_APOLLON, "Body identifier for the Uranian object Apollon."),
    CONST_INT(SE_APP_TO_TRUE,
        "Remove atmospheric refraction to convert apparent altitude to\n"
        "true altitude."),
    CONST_INT(SE_ARMC,
        "Index of the right ascension of the Midheaven in the house\n"
        "points."),
    CONST_INT(SE_ASC, "Index of the Ascendant in the additional house points."),
    CONST_STRING(SE_ASTNAMFILE, "Filename of the asteroid name catalogue."),
    CONST_INT(SE_AST_OFFSET,
        "Add the numbered asteroid's catalogue number to obtain its body\n"
        "identifier."),
    CONST_FLOAT(SE_AUNIT_TO_KM, "Kilometers per astronomical unit."),
    CONST_FLOAT(SE_AUNIT_TO_LIGHTYEAR, "Light-years per astronomical unit."),
    CONST_FLOAT(SE_AUNIT_TO_PARSEC, "Parsecs per astronomical unit."),
    CONST_INT(SE_BIT_ASTRO_TWILIGHT,
        "Search for astronomical twilight with the Sun 18 degrees below\n"
        "the horizon."),
    CONST_INT(SE_BIT_CIVIL_TWILIGHT,
        "Search for civil twilight with the Sun 6 degrees below the\n"
        "horizon."),
    CONST_INT(SE_BIT_DISC_BOTTOM,
        "Search for rising or setting of the lower limb of the disc."),
    CONST_INT(SE_BIT_DISC_CENTER,
        "Search for rising or setting of the center of the body's disc."),
    CONST_INT(SE_BIT_FIXED_DISC_SIZE,
        "Ignore how distance changes the apparent disc size."),
    CONST_INT(SE_BIT_FORCE_SLOW_METHOD,
        "Native test flag forcing the older rise and set algorithm."),
    CONST_INT(SE_BIT_GEOCTR_NO_ECL_LAT,
        "Use the geocentric position and ignore ecliptic latitude."),
    CONST_INT(SE_BIT_HINDU_RISING,
        "Use the disc center, no refraction, and zero geocentric ecliptic\n"
        "latitude."),
    CONST_INT(SE_BIT_NAUTIC_TWILIGHT,
        "Search for nautical twilight with the Sun 12 degrees below the\n"
        "horizon."),
    CONST_INT(SE_BIT_NO_REFRACTION,
        "Ignore atmospheric refraction in a rise or set calculation."),
    CONST_INT(SE_CALC_ITRANSIT, "Search for the next lower meridian transit."),
    CONST_INT(SE_CALC_MTRANSIT, "Search for the next upper meridian transit."),
    CONST_INT(SE_CALC_RISE, "Search for the next rising of the body."),
    CONST_INT(SE_CALC_SET, "Search for the next setting of the body."),
    CONST_INT(SE_CERES, "Body identifier for Ceres."),
    CONST_INT(SE_CHIRON, "Body identifier for Chiron."),
    CONST_INT(SE_COASC1,
        "Index of Walter Koch's co-Ascendant in the additional house\n"
        "points."),
    CONST_INT(SE_COASC2,
        "Index of Michael Munkasey's co-Ascendant in the additional house\n"
        "points."),
    CONST_INT(SE_COMET_OFFSET,
        "Reserved offset for comet identifiers in the native header."),
    CONST_INT(SE_COSMICAL_SETTING, "Alias for ``SE_ACRONYCHAL_SETTING``."),
    CONST_INT(SE_CUPIDO, "Body identifier for the Uranian object Cupido."),
    CONST_FLOAT(SE_DELTAT_AUTOMATIC,
        "Pass to ``set_delta_t_userdef()`` to restore automatic Delta T."),
    CONST_INT(SE_DE_NUMBER,
        "Default JPL DE number used when no Swiss planetary file is open."),
    CONST_INT(SE_EARTH, "Body identifier for the Earth."),
    CONST_INT(SE_ECL2HOR,
        "Convert ecliptic longitude and latitude to horizontal\n"
        "coordinates."),
    CONST_INT(SE_ECL_1ST_VISIBLE,
        "First contact or start of the partial phase is visible."),
    CONST_INT(SE_ECL_2ND_VISIBLE,
        "Second contact or start of the total phase is visible."),
    CONST_INT(SE_ECL_3RD_VISIBLE,
        "Third contact or end of the total phase is visible."),
    CONST_INT(SE_ECL_4TH_VISIBLE,
        "Fourth contact or end of the partial phase is visible."),
    CONST_INT(SE_ECL_ALLTYPES_LUNAR,
        "Mask covering total, partial, and penumbral lunar eclipses."),
    CONST_INT(SE_ECL_ALLTYPES_SOLAR,
        "Mask covering all solar eclipse types, including centrality\n"
        "flags."),
    CONST_INT(SE_ECL_ANNULAR, "Annular solar eclipse type flag."),
    CONST_INT(SE_ECL_ANNULAR_TOTAL,
        "Hybrid solar eclipse type, annular and total along different\n"
        "parts of its path."),
    CONST_INT(SE_ECL_CENTRAL,
        "Solar eclipse or occultation whose central axis intersects Earth."),
    CONST_INT(SE_ECL_HYBRID, "Alias for ``SE_ECL_ANNULAR_TOTAL``."),
    CONST_INT(SE_ECL_MAX_VISIBLE,
        "The maximum phase is visible from the specified location."),
    CONST_INT(SE_ECL_NONCENTRAL,
        "Solar eclipse or occultation whose central axis misses Earth."),
    CONST_INT(SE_ECL_NUT,
        "Request true and mean obliquity and nutation in longitude and\n"
        "obliquity."),
    CONST_INT(SE_ECL_OCC_BEG_DAYLIGHT,
        "The occultation begins while the Sun is above the horizon."),
    CONST_INT(SE_ECL_OCC_END_DAYLIGHT,
        "The occultation ends while the Sun is above the horizon."),
    CONST_INT(SE_ECL_ONE_TRY,
        "Check only the next lunar conjunction during an occultation\n"
        "search."),
    CONST_INT(SE_ECL_PARTBEG_VISIBLE,
        "Alias for ``SE_ECL_1ST_VISIBLE``, used for the lunar partial\n"
        "phase."),
    CONST_INT(SE_ECL_PARTEND_VISIBLE,
        "Alias for ``SE_ECL_4TH_VISIBLE``, used for the lunar partial\n"
        "phase."),
    CONST_INT(SE_ECL_PARTIAL, "Partial eclipse type flag."),
    CONST_INT(SE_ECL_PENUMBBEG_VISIBLE,
        "The start of the penumbral lunar phase is visible."),
    CONST_INT(SE_ECL_PENUMBEND_VISIBLE,
        "The end of the penumbral lunar phase is visible."),
    CONST_INT(SE_ECL_PENUMBRAL, "Penumbral lunar eclipse type flag."),
    CONST_INT(SE_ECL_TOTAL, "Total eclipse type flag."),
    CONST_INT(SE_ECL_TOTBEG_VISIBLE,
        "Alias for ``SE_ECL_2ND_VISIBLE``, used for the lunar total phase."),
    CONST_INT(SE_ECL_TOTEND_VISIBLE,
        "Alias for ``SE_ECL_3RD_VISIBLE``, used for the lunar total phase."),
    CONST_INT(SE_ECL_VISIBLE,
        "At least part of the event is visible from the specified\n"
        "location."),
    CONST_STRING(SE_EPHE_PATH,
        "Platform-dependent built-in search path for ephemeris files."),
    CONST_INT(SE_EQU2HOR,
        "Convert right ascension and declination to horizontal\n"
        "coordinates."),
    CONST_INT(SE_EQUASC,
        "Index of the equatorial Ascendant in the additional house points."),
    CONST_INT(SE_EVENING_FIRST,
        "Select first evening visibility in a heliacal event search."),
    CONST_INT(SE_EVENING_LAST, "Alias for ``SE_HELIACAL_SETTING``."),
    CONST_STRING(SE_FICTFILE,
        "Filename for user-supplied fictitious orbital elements."),
    CONST_INT(SE_FICT_MAX,
        "Highest body identifier reserved for fictitious objects."),
    CONST_INT(SE_FICT_OFFSET,
        "First body identifier reserved for fictitious objects."),
    CONST_INT(SE_FICT_OFFSET_1,
        "Value one below the first fictitious-object identifier."),
    CONST_INT(SE_FIXSTAR,
        "Body identifier for fixed-star operations that take a separate\n"
        "name."),
    CONST_STRING(SE_FNAME_DE200,
        "Conventional binary JPL DE200 ephemeris filename."),
    CONST_STRING(SE_FNAME_DE403,
        "Conventional binary JPL DE403 ephemeris filename."),
    CONST_STRING(SE_FNAME_DE404,
        "Conventional binary JPL DE404 ephemeris filename."),
    CONST_STRING(SE_FNAME_DE405,
        "Conventional binary JPL DE405 ephemeris filename."),
    CONST_STRING(SE_FNAME_DE406,
        "Conventional binary JPL DE406 ephemeris filename."),
    CONST_STRING(SE_FNAME_DE431,
        "Conventional binary JPL DE431 ephemeris filename."),
    CONST_STRING(SE_FNAME_DE441,
        "Conventional binary JPL DE441 ephemeris filename."),
    CONST_STRING(SE_FNAME_DFT, "Default JPL filename, currently DE441."),
    CONST_STRING(SE_FNAME_DFT3,
        "Default JPL filename for Swiss Ephemeris 3, currently DE441."),
    CONST_INT(SE_GREG_CAL,
        "Select the Gregorian calendar for date conversions."),
    CONST_INT(SE_HADES, "Body identifier for the Uranian object Hades."),
    CONST_INT(SE_HARRINGTON,
        "Body identifier for the fictitious object Harrington."),
    CONST_INT(SE_HELFLAG_AV, "Alias for the VR arcus visionis method flag."),
    CONST_INT(SE_HELFLAG_AVKIND,
        "Mask containing all native arcus visionis method flags."),
    CONST_INT(SE_HELFLAG_AVKIND_MIN7,
        "Use a solar altitude of -7 degrees in the arcus visionis method."),
    CONST_INT(SE_HELFLAG_AVKIND_MIN9,
        "Use a solar altitude of -9 degrees in the arcus visionis method."),
    CONST_INT(SE_HELFLAG_AVKIND_PTO,
        "Select the Ptolemaic arcus visionis method for heliacal\n"
        "calculations."),
    CONST_INT(SE_HELFLAG_AVKIND_VR,
        "Select the VR arcus visionis method for heliacal calculations."),
    CONST_INT(SE_HELFLAG_HIGH_PRECISION,
        "Request the high-precision heliacal calculation."),
    CONST_INT(SE_HELFLAG_LONG_SEARCH,
        "Allow a heliacal search to continue over a longer interval."),
    CONST_INT(SE_HELFLAG_NO_DETAILS,
        "Skip detailed timing in non-lunar visibility-limit searches.\n"
        "The first date can change. Lunar searches can still return all\n"
        "three dates (SWE-015)."),
    CONST_INT(SE_HELFLAG_OPTICAL_PARAMS,
        "Use the observer's optical aid settings when estimating\n"
        "visibility."),
    CONST_INT(SE_HELFLAG_SEARCH_1_PERIOD,
        "Limit the search to one synodic period."),
    CONST_INT(SE_HELFLAG_VISLIM_DARK,
        "Compute the visibility limit assuming a dark sky."),
    CONST_INT(SE_HELFLAG_VISLIM_NOMOON,
        "Ignore moonlight in the visibility limit calculation."),
    CONST_INT(SE_HELFLAG_VISLIM_PHOTOPIC,
        "Native test flag for photopic vision in visibility calculations."),
    CONST_INT(SE_HELFLAG_VISLIM_SCOTOPIC,
        "Native test flag for scotopic vision in visibility calculations."),
    CONST_INT(SE_HELIACAL_RISING, "Select first morning visibility."),
    CONST_INT(SE_HELIACAL_SETTING, "Select last evening visibility."),
    CONST_INT(SE_HOR2ECL,
        "Convert horizontal coordinates to ecliptic longitude and\n"
        "latitude."),
    CONST_INT(SE_HOR2EQU,
        "Convert horizontal coordinates to right ascension and\n"
        "declination."),
    CONST_INT(SE_INTP_APOG,
        "Body identifier for the interpolated lunar apogee."),
    CONST_INT(SE_INTP_PERG,
        "Body identifier for the interpolated lunar perigee."),
    CONST_INT(SE_ISIS, "Body identifier for the fictitious object Isis."),
    CONST_INT(SE_JUL_CAL, "Select the Julian calendar for date conversions."),
    CONST_INT(SE_JUNO, "Body identifier for Juno."),
    CONST_INT(SE_JUPITER, "Body identifier for Jupiter."),
    CONST_INT(SE_KRONOS, "Body identifier for the Uranian object Kronos."),
    CONST_INT(SE_MARS, "Body identifier for Mars."),
    CONST_INT(SE_MAX_STNAME,
        "Maximum fixed-star name length in the C API. A native buffer for\n"
        "the returned name needs twice this space."),
    CONST_INT(SE_MC, "Index of the Midheaven in the additional house points."),
    CONST_INT(SE_MEAN_APOG, "Body identifier for the mean lunar apogee."),
    CONST_INT(SE_MEAN_NODE,
        "Body identifier for the mean ascending lunar node."),
    CONST_INT(SE_MERCURY, "Body identifier for Mercury."),
    CONST_INT(SE_MIXEDOPIC_FLAG,
        "Visibility status mask for proximity to the photopic/scotopic\n"
        "transition. The bundled libswe leaves this mask unset (SWE-014)."),
    CONST_INT(SE_MODEL_BIAS, "Model settings slot for reference frame bias."),
    CONST_INT(SE_MODEL_DELTAT, "Model settings slot for Delta T."),
    CONST_INT(SE_MODEL_JPLHORA_MODE,
        "Model settings slot for approximate JPL Horizons emulation."),
    CONST_INT(SE_MODEL_JPLHOR_MODE,
        "Model settings slot for direct JPL Horizons emulation."),
    CONST_INT(SE_MODEL_NUT, "Model settings slot for nutation."),
    CONST_INT(SE_MODEL_PREC_LONGTERM,
        "Model settings slot for long-term precession."),
    CONST_INT(SE_MODEL_PREC_SHORTTERM,
        "Model settings slot for short-term precession."),
    CONST_INT(SE_MODEL_SIDT, "Model settings slot for sidereal time."),
    CONST_INT(SE_MOON, "Body identifier for the Moon."),
    CONST_INT(SE_MORNING_FIRST, "Alias for ``SE_HELIACAL_RISING``."),
    CONST_INT(SE_MORNING_LAST,
        "Select last morning visibility in a heliacal event search."),
    CONST_INT(SE_NALL_NAT_POINTS,
        "Sum of the built-in body count and the built-in fictitious\n"
        "element count."),
    CONST_INT(SE_NASCMC, "Number of defined additional house-point indices."),
    CONST_INT(SE_NEPTUNE, "Body identifier for Neptune."),
    CONST_INT(SE_NEPTUNE_ADAMS,
        "Body identifier for the fictitious object Neptune Adams."),
    CONST_INT(SE_NEPTUNE_LEVERRIER,
        "Body identifier for the fictitious object Neptune Leverrier."),
    CONST_INT(SE_NFICT_ELEM, "Number of built-in fictitious orbital elements."),
    CONST_INT(SE_NIBIRU, "Body identifier for the fictitious object Nibiru."),
    CONST_INT(SE_NODBIT_FOPOINT,
        "Return the second orbital focus in place of the aphelion."),
    CONST_INT(SE_NODBIT_MEAN,
        "Use mean nodes and apsides where a mean model is available."),
    CONST_INT(SE_NODBIT_OSCU, "Calculate osculating nodes and apsides."),
    CONST_INT(SE_NODBIT_OSCU_BAR,
        "Use barycentric motion for osculating nodes and apsides beyond\n"
        "Jupiter."),
    CONST_INT(SE_NPLANETS,
        "Number of built-in body identifiers before offsets and fictitious\n"
        "bodies."),
    CONST_INT(SE_NSIDM_PREDEF,
        "Number of predefined sidereal modes, excluding the user-defined\n"
        "mode."),
    CONST_INT(SE_OSCU_APOG, "Body identifier for the osculating lunar apogee."),
    CONST_INT(SE_PALLAS, "Body identifier for Pallas."),
    CONST_INT(SE_PHOLUS, "Body identifier for Pholus."),
    CONST_INT(SE_PHOTOPIC_FLAG,
        "Visibility result indicating daylight-adapted vision."),
    CONST_INT(SE_PLMOON_OFFSET,
        "Add 100 times the planet identifier and the moon number to this\n"
        "offset."),
    CONST_INT(SE_PLUTO, "Body identifier for Pluto."),
    CONST_INT(SE_PLUTO_LOWELL,
        "Body identifier for the fictitious object Pluto Lowell."),
    CONST_INT(SE_PLUTO_PICKERING,
        "Body identifier for the fictitious object Pluto Pickering."),
    CONST_INT(SE_POLASC,
        "Index of Michael Munkasey's polar Ascendant in the house points."),
    CONST_INT(SE_POSEIDON, "Body identifier for the Uranian object Poseidon."),
    CONST_INT(SE_PROSERPINA,
        "Body identifier for the fictitious object Proserpina."),
    CONST_INT(SE_SATURN, "Body identifier for Saturn."),
    CONST_INT(SE_SCOTOPIC_FLAG,
        "Visibility result indicating dark-adapted vision."),
    CONST_INT(SE_SIDBITS,
        "Boundary between the basic sidereal mode number and its modifier\n"
        "bits."),
    CONST_INT(SE_SIDBIT_ECL_DATE,
        "Measure the ayanamsha on the ecliptic of date."),
    CONST_INT(SE_SIDBIT_ECL_T0,
        "Project sidereal positions onto the ecliptic of the reference\n"
        "epoch."),
    CONST_INT(SE_SIDBIT_NO_PREC_OFFSET,
        "Test flag that omits the constant ayanamsha precession offset."),
    CONST_INT(SE_SIDBIT_PREC_ORIG,
        "Test flag that uses the ayanamsha's original precession model."),
    CONST_INT(SE_SIDBIT_SSY_PLANE,
        "Project sidereal positions onto the solar system's invariable\n"
        "plane."),
    CONST_INT(SE_SIDBIT_USER_UT,
        "Interpret the epoch of a user-defined ayanamsha as UT rather than\n"
        "TT."),
    CONST_INT(SE_SIDM_ALDEBARAN_15TAU,
        "Select the ayanamsha placing Aldebaran at 15 degrees Taurus."),
    CONST_INT(SE_SIDM_ARYABHATA, "Select the Aryabhata ayanamsha."),
    CONST_INT(SE_SIDM_ARYABHATA_522,
        "Select the Aryabhata ayanamsha with reference epoch 522 CE."),
    CONST_INT(SE_SIDM_ARYABHATA_MSUN,
        "Select the Aryabhata ayanamsha based on the mean Sun."),
    CONST_INT(SE_SIDM_B1950,
        "Use the equinox of B1950 as the sidereal reference."),
    CONST_INT(SE_SIDM_BABYL_BRITTON, "Select Britton's Babylonian ayanamsha."),
    CONST_INT(SE_SIDM_BABYL_ETPSC,
        "Select the Babylonian ayanamsha based on Eta Piscium."),
    CONST_INT(SE_SIDM_BABYL_HUBER, "Select Huber's Babylonian ayanamsha."),
    CONST_INT(SE_SIDM_BABYL_KUGLER1,
        "Select Kugler's first Babylonian ayanamsha."),
    CONST_INT(SE_SIDM_BABYL_KUGLER2,
        "Select Kugler's second Babylonian ayanamsha."),
    CONST_INT(SE_SIDM_BABYL_KUGLER3,
        "Select Kugler's third Babylonian ayanamsha."),
    CONST_INT(SE_SIDM_DELUCE, "Select the De Luce ayanamsha."),
    CONST_INT(SE_SIDM_DJWHAL_KHUL, "Select the Djwhal Khul ayanamsha."),
    CONST_INT(SE_SIDM_FAGAN_BRADLEY, "Select the Fagan-Bradley ayanamsha."),
    CONST_INT(SE_SIDM_GALALIGN_MARDYKS,
        "Select Mardyks's Galactic Alignment ayanamsha."),
    CONST_INT(SE_SIDM_GALCENT_0SAG,
        "Select the ayanamsha placing the Galactic Center at 0 degrees\n"
        "Sagittarius."),
    CONST_INT(SE_SIDM_GALCENT_COCHRANE,
        "Select Cochrane's ayanamsha placing the Galactic Center at 0\n"
        "degrees Capricorn."),
    CONST_INT(SE_SIDM_GALCENT_MULA_WILHELM,
        "Select Wilhelm's Galactic Center and Mula ayanamsha."),
    CONST_INT(SE_SIDM_GALCENT_RGILBRAND,
        "Select Raymond Gil Brand's Galactic Center ayanamsha."),
    CONST_INT(SE_SIDM_GALEQU_FIORENZA,
        "Select Fiorenza's Galactic Equator ayanamsha."),
    CONST_INT(SE_SIDM_GALEQU_IAU1958,
        "Select the ayanamsha based on the IAU 1958 Galactic Equator."),
    CONST_INT(SE_SIDM_GALEQU_MULA,
        "Select the Galactic Equator ayanamsha with Mula as its reference."),
    CONST_INT(SE_SIDM_GALEQU_TRUE,
        "Select the ayanamsha based on the true Galactic Equator."),
    CONST_INT(SE_SIDM_HIPPARCHOS, "Select the Hipparchus ayanamsha."),
    CONST_INT(SE_SIDM_J1900,
        "Use the equinox of J1900 as the sidereal reference."),
    CONST_INT(SE_SIDM_J2000,
        "Use the equinox of J2000 as the sidereal reference."),
    CONST_INT(SE_SIDM_JN_BHASIN, "Select the J. N. Bhasin ayanamsha."),
    CONST_INT(SE_SIDM_KRISHNAMURTI, "Select the Krishnamurti ayanamsha."),
    CONST_INT(SE_SIDM_KRISHNAMURTI_VP291,
        "Select the Krishnamurti ayanamsha with a vernal-point epoch in\n"
        "291 CE."),
    CONST_INT(SE_SIDM_LAHIRI, "Select the standard Lahiri ayanamsha."),
    CONST_INT(SE_SIDM_LAHIRI_1940, "Select the 1940 Lahiri ayanamsha."),
    CONST_INT(SE_SIDM_LAHIRI_ICRC,
        "Select the Lahiri ayanamsha of the Indian Calendar Reform\n"
        "Committee."),
    CONST_INT(SE_SIDM_LAHIRI_VP285,
        "Select the Lahiri ayanamsha with a vernal-point epoch in 285 CE."),
    CONST_INT(SE_SIDM_RAMAN, "Select the Raman ayanamsha."),
    CONST_INT(SE_SIDM_SASSANIAN, "Select the Sassanian ayanamsha."),
    CONST_INT(SE_SIDM_SS_CITRA,
        "Select the Suryasiddhanta reference based on Citra."),
    CONST_INT(SE_SIDM_SS_REVATI,
        "Select the Suryasiddhanta reference based on Revati."),
    CONST_INT(SE_SIDM_SURYASIDDHANTA, "Select the Suryasiddhanta ayanamsha."),
    CONST_INT(SE_SIDM_SURYASIDDHANTA_MSUN,
        "Select the Suryasiddhanta ayanamsha based on the mean Sun."),
    CONST_INT(SE_SIDM_TRUE_CITRA,
        "Select the ayanamsha based on the true position of Citra (Spica)."),
    CONST_INT(SE_SIDM_TRUE_MULA,
        "Select the ayanamsha based on the true position of Mula."),
    CONST_INT(SE_SIDM_TRUE_PUSHYA,
        "Select the ayanamsha based on the true position of Pushya."),
    CONST_INT(SE_SIDM_TRUE_REVATI,
        "Select the ayanamsha based on the true position of Revati."),
    CONST_INT(SE_SIDM_TRUE_SHEORAN, "Select Sheoran's true-star ayanamsha."),
    CONST_INT(SE_SIDM_USER,
        "Select a user-defined ayanamsha with a supplied reference epoch\n"
        "and offset."),
    CONST_INT(SE_SIDM_USHASHASHI, "Select the Usha-Shashi ayanamsha."),
    CONST_INT(SE_SIDM_VALENS_MOON,
        "Select the Vettius Valens ayanamsha based on the Moon."),
    CONST_INT(SE_SIDM_YUKTESHWAR, "Select the Yukteshwar ayanamsha."),
    CONST_INT(SE_SPLIT_DEG_KEEP_DEG,
        "Prevent rounding from carrying the angle into the next whole\n"
        "degree."),
    CONST_INT(SE_SPLIT_DEG_KEEP_SIGN,
        "Prevent rounding from carrying the angle into another sign or\n"
        "nakshatra."),
    CONST_INT(SE_SPLIT_DEG_NAKSHATRA,
        "Split into a nakshatra index and the angle within that lunar\n"
        "mansion."),
    CONST_INT(SE_SPLIT_DEG_ROUND_DEG,
        "Round the angle to the nearest degree before splitting it."),
    CONST_INT(SE_SPLIT_DEG_ROUND_MIN,
        "Round the angle to the nearest arcminute before splitting it."),
    CONST_INT(SE_SPLIT_DEG_ROUND_SEC,
        "Round the angle to the nearest arcsecond before splitting it."),
    CONST_INT(SE_SPLIT_DEG_ZODIACAL,
        "Split into a zodiac sign index and the angle within that sign."),
    CONST_STRING(SE_STARFILE, "Filename of the standard fixed-star catalogue."),
    CONST_STRING(SE_STARFILE_OLD,
        "Filename of the older fixed-star catalogue used as a fallback."),
    CONST_INT(SE_SUN, "Body identifier for the Sun."),
    CONST_FLOAT(SE_TIDAL_26,
        "Conventional lunar tidal acceleration of -26 arcseconds per\n"
        "century squared."),
    CONST_INT(SE_TIDAL_AUTOMATIC,
        "Pass to ``set_tid_acc()`` to restore automatic tidal\n"
        "acceleration."),
    CONST_FLOAT(SE_TIDAL_DE200,
        "Lunar tidal acceleration for DE200, in arcseconds per century\n"
        "squared."),
    CONST_FLOAT(SE_TIDAL_DE403,
        "Lunar tidal acceleration for DE403, in arcseconds per century\n"
        "squared."),
    CONST_FLOAT(SE_TIDAL_DE404,
        "Lunar tidal acceleration for DE404, in arcseconds per century\n"
        "squared."),
    CONST_FLOAT(SE_TIDAL_DE405,
        "Lunar tidal acceleration for DE405, in arcseconds per century\n"
        "squared."),
    CONST_FLOAT(SE_TIDAL_DE406,
        "Lunar tidal acceleration for DE406, in arcseconds per century\n"
        "squared."),
    CONST_FLOAT(SE_TIDAL_DE421,
        "Lunar tidal acceleration for DE421, in arcseconds per century\n"
        "squared."),
    CONST_FLOAT(SE_TIDAL_DE422,
        "Lunar tidal acceleration for DE422, in arcseconds per century\n"
        "squared."),
    CONST_FLOAT(SE_TIDAL_DE430,
        "Lunar tidal acceleration for DE430, in arcseconds per century\n"
        "squared."),
    CONST_FLOAT(SE_TIDAL_DE431,
        "Lunar tidal acceleration for DE431, in arcseconds per century\n"
        "squared."),
    CONST_FLOAT(SE_TIDAL_DE441,
        "Lunar tidal acceleration for DE441, in arcseconds per century\n"
        "squared."),
    CONST_FLOAT(SE_TIDAL_DEFAULT,
        "Default lunar tidal acceleration, currently the DE441 value."),
    CONST_FLOAT(SE_TIDAL_JPLEPH,
        "Default JPL lunar tidal acceleration before file selection."),
    CONST_FLOAT(SE_TIDAL_MOSEPH,
        "Moshier lunar tidal acceleration, equal to the DE404 value."),
    CONST_FLOAT(SE_TIDAL_STEPHENSON_2016,
        "Lunar tidal acceleration for the 2016 Delta T model, in\n"
        "arcseconds per century squared."),
    CONST_FLOAT(SE_TIDAL_STEPHENSON_2020,
        "Lunar tidal acceleration for the 2020 Delta T addendum, in\n"
        "arcseconds per century squared."),
    CONST_FLOAT(SE_TIDAL_SWIEPH,
        "Default Swiss Ephemeris lunar tidal acceleration before file\n"
        "selection."),
    CONST_INT(SE_TRUE_NODE,
        "Body identifier for the osculating ascending lunar node."),
    CONST_INT(SE_TRUE_TO_APP,
        "Apply atmospheric refraction to convert true altitude to apparent\n"
        "altitude."),
    CONST_INT(SE_URANUS, "Body identifier for Uranus."),
    CONST_INT(SE_VARUNA,
        "Body identifier for the numbered trans-Neptunian object 20000\n"
        "Varuna."),
    CONST_INT(SE_VENUS, "Body identifier for Venus."),
    CONST_INT(SE_VERTEX, "Index of the Vertex in the additional house points."),
    CONST_INT(SE_VESTA, "Body identifier for Vesta."),
    CONST_INT(SE_VULCAN, "Body identifier for the fictitious object Vulcan."),
    CONST_INT(SE_VULKANUS, "Body identifier for the Uranian object Vulkanus."),
    CONST_INT(SE_WALDEMATH,
        "Body identifier for the fictitious object Waldemath."),
    CONST_INT(SE_WHITE_MOON,
        "Body identifier for the fictitious object White Moon."),
    CONST_INT(SE_ZEUS, "Body identifier for the Uranian object Zeus."),
    CONST_INT(SIMULATE_VICTORVB,
        "Native compile-time switch for the Victor Reijs visibility\n"
        "simulation."),
    CONST_FLOAT(TJD_INVALID,
        "Sentinel Julian day used by libswe for unavailable timing values."),
};

#undef CONST_INT
#undef CONST_FLOAT
#undef CONST_STRING

static int
capi_add_float_constant(PyObject *module, const char *name, double value)
{
    PyObject *object = PyFloat_FromDouble(value);

    if (object == NULL) {
        return -1;
    }
    if (PyModule_AddObject(module, name, object) < 0) {
        Py_DECREF(object);
        return -1;
    }
    return 0;
}

static int
capi_add_constants(PyObject *module)
{
    const size_t count = sizeof(capi_constants) / sizeof(capi_constants[0]);
    PyObject *docs = PyDict_New();
    if (docs == NULL) {
        return -1;
    }

    for (size_t i = 0; i < count; i++) {
        const struct capi_constant *entry = &capi_constants[i];
        int status;
        switch (entry->type) {
        case CAPI_CONSTANT_INT:
            status = PyModule_AddIntConstant(
                module, entry->name, entry->value.integer);
            break;
        case CAPI_CONSTANT_FLOAT:
            status = capi_add_float_constant(
                module, entry->name, entry->value.real);
            break;
        case CAPI_CONSTANT_STRING:
            status = PyModule_AddStringConstant(
                module, entry->name, entry->value.string);
            break;
        default:
            PyErr_SetString(PyExc_SystemError, "unknown CAPI constant type");
            goto error;
        }
        if (status < 0) {
            goto error;
        }

        PyObject *doc = PyUnicode_FromString(entry->doc);
        if (doc == NULL) {
            goto error;
        }
        status = PyDict_SetItemString(docs, entry->name, doc);
        Py_DECREF(doc);
        if (status < 0) {
            goto error;
        }
    }

    if (PyModule_AddObject(module, "_constant_docs", docs) == 0) {
        return 0;
    }

error:
    Py_DECREF(docs);
    return -1;
}
