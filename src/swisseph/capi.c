/*
 * Copyright (c) 2007-2026 Stanislas Marquis <stan@astrorigin.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <swephexp.h>

#include "capi/constants.c"
#include "capi/helpers.c"
#include "capi/swe_azalt.c"
#include "capi/swe_azalt_rev.c"
#include "capi/swe_calc.c"
#include "capi/swe_calc_pctr.c"
#include "capi/swe_calc_ut.c"
#include "capi/swe_close.c"
#include "capi/swe_cotrans.c"
#include "capi/swe_cotrans_sp.c"
#include "capi/swe_cs2degstr.c"
#include "capi/swe_cs2lonlatstr.c"
#include "capi/swe_cs2timestr.c"
#include "capi/swe_csnorm.c"
#include "capi/swe_csroundsec.c"
#include "capi/swe_d2l.c"
#include "capi/swe_date_conversion.c"
#include "capi/swe_day_of_week.c"
#include "capi/swe_deg_midp.c"
#include "capi/swe_degnorm.c"
#include "capi/swe_deltat.c"
#include "capi/swe_deltat_ex.c"
#include "capi/swe_difcs2n.c"
#include "capi/swe_difcsn.c"
#include "capi/swe_difdeg2n.c"
#include "capi/swe_difdegn.c"
#include "capi/swe_difrad2n.c"
#include "capi/swe_fixstar.c"
#include "capi/swe_fixstar2.c"
#include "capi/swe_fixstar2_mag.c"
#include "capi/swe_fixstar2_ut.c"
#include "capi/swe_fixstar_mag.c"
#include "capi/swe_fixstar_ut.c"
#include "capi/swe_gauquelin_sector.c"
#include "capi/swe_get_astro_models.c"
#include "capi/swe_get_ayanamsa.c"
#include "capi/swe_get_ayanamsa_ex.c"
#include "capi/swe_get_ayanamsa_ex_ut.c"
#include "capi/swe_get_ayanamsa_name.c"
#include "capi/swe_get_ayanamsa_ut.c"
#include "capi/swe_get_current_file_data.c"
#include "capi/swe_get_denum.c"
#include "capi/swe_get_library_path.c"
#include "capi/swe_get_orbital_elements.c"
#include "capi/swe_get_planet_name.c"
#include "capi/swe_get_tid_acc.c"
#include "capi/swe_heliacal_angle.c"
#include "capi/swe_heliacal_pheno_ut.c"
#include "capi/swe_heliacal_ut.c"
#include "capi/swe_helio_cross.c"
#include "capi/swe_helio_cross_ut.c"
#include "capi/swe_house_name.c"
#include "capi/swe_house_pos.c"
#include "capi/swe_houses.c"
#include "capi/swe_houses_armc.c"
#include "capi/swe_houses_armc_ex2.c"
#include "capi/swe_houses_ex.c"
#include "capi/swe_houses_ex2.c"
#include "capi/swe_jdet_to_utc.c"
#include "capi/swe_jdut1_to_utc.c"
#include "capi/swe_julday.c"
#include "capi/swe_lat_to_lmt.c"
#include "capi/swe_lmt_to_lat.c"
#include "capi/swe_lun_eclipse_how.c"
#include "capi/swe_lun_eclipse_when.c"
#include "capi/swe_lun_eclipse_when_loc.c"
#include "capi/swe_lun_occult_when_glob.c"
#include "capi/swe_lun_occult_when_loc.c"
#include "capi/swe_lun_occult_where.c"
#include "capi/swe_mooncross.c"
#include "capi/swe_mooncross_node.c"
#include "capi/swe_mooncross_node_ut.c"
#include "capi/swe_mooncross_ut.c"
#include "capi/swe_nod_aps.c"
#include "capi/swe_nod_aps_ut.c"
#include "capi/swe_orbit_max_min_true_distance.c"
#include "capi/swe_pheno.c"
#include "capi/swe_pheno_ut.c"
#include "capi/swe_rad_midp.c"
#include "capi/swe_radnorm.c"
#include "capi/swe_refrac.c"
#include "capi/swe_refrac_extended.c"
#include "capi/swe_revjul.c"
#include "capi/swe_rise_trans.c"
#include "capi/swe_rise_trans_true_hor.c"
#include "capi/swe_set_astro_models.c"
#include "capi/swe_set_delta_t_userdef.c"
#include "capi/swe_set_ephe_path.c"
#include "capi/swe_set_interpolate_nut.c"
#include "capi/swe_set_jpl_file.c"
#include "capi/swe_set_lapse_rate.c"
#include "capi/swe_set_sid_mode.c"
#include "capi/swe_set_tid_acc.c"
#include "capi/swe_set_topo.c"
#include "capi/swe_sidtime.c"
#include "capi/swe_sidtime0.c"
#include "capi/swe_sol_eclipse_how.c"
#include "capi/swe_sol_eclipse_when_glob.c"
#include "capi/swe_sol_eclipse_when_loc.c"
#include "capi/swe_sol_eclipse_where.c"
#include "capi/swe_solcross.c"
#include "capi/swe_solcross_ut.c"
#include "capi/swe_split_deg.c"
#include "capi/swe_time_equ.c"
#include "capi/swe_topo_arcus_visionis.c"
#include "capi/swe_utc_time_zone.c"
#include "capi/swe_utc_to_jd.c"
#include "capi/swe_version.c"
#include "capi/swe_vis_limit_mag.c"

PyDoc_STRVAR(
    capi_module_doc,
    "Native CPython interface to the Swiss Ephemeris C API.\n"
    "\n"
    "This module closely mirrors the public functions and constants declared\n"
    "in ``swephexp.h``. Function names retain their ``swe_`` prefix. Return\n"
    "codes and error messages are preserved instead of being translated into\n"
    "a Python-oriented interface.\n"
    "\n"
    "The extension rejects unsafe inputs before calling the library. This\n"
    "includes dates outside the safe ephemeris range and catalogue numbers\n"
    "that would overflow an integer conversion.\n"
    "\n"
    "Use :mod:`swisseph` for the higher-level Python interface."
);

static PyMethodDef capi_methods[] = {
    {
        "swe_azalt",
        capi_swe_azalt,
        METH_VARARGS,
        capi_swe_azalt_doc
    },
    {
        "swe_azalt_rev",
        capi_swe_azalt_rev,
        METH_VARARGS,
        capi_swe_azalt_rev_doc
    },
    {
        "swe_calc",
        capi_swe_calc,
        METH_VARARGS,
        capi_swe_calc_doc
    },
    {
        "swe_calc_pctr",
        capi_swe_calc_pctr,
        METH_VARARGS,
        capi_swe_calc_pctr_doc
    },
    {
        "swe_calc_ut",
        capi_swe_calc_ut,
        METH_VARARGS,
        capi_swe_calc_ut_doc
    },
    {
        "swe_close",
        capi_swe_close,
        METH_NOARGS,
        capi_swe_close_doc
    },
    {
        "swe_cotrans",
        capi_swe_cotrans,
        METH_VARARGS,
        capi_swe_cotrans_doc
    },
    {
        "swe_cotrans_sp",
        capi_swe_cotrans_sp,
        METH_VARARGS,
        capi_swe_cotrans_sp_doc
    },
    {
        "swe_cs2degstr",
        capi_swe_cs2degstr,
        METH_VARARGS,
        capi_swe_cs2degstr_doc
    },
    {
        "swe_cs2lonlatstr",
        capi_swe_cs2lonlatstr,
        METH_VARARGS,
        capi_swe_cs2lonlatstr_doc
    },
    {
        "swe_cs2timestr",
        capi_swe_cs2timestr,
        METH_VARARGS,
        capi_swe_cs2timestr_doc
    },
    {
        "swe_csnorm",
        capi_swe_csnorm,
        METH_VARARGS,
        capi_swe_csnorm_doc
    },
    {
        "swe_csroundsec",
        capi_swe_csroundsec,
        METH_VARARGS,
        capi_swe_csroundsec_doc
    },
    {
        "swe_d2l",
        capi_swe_d2l,
        METH_VARARGS,
        capi_swe_d2l_doc
    },
    {
        "swe_date_conversion",
        capi_swe_date_conversion,
        METH_VARARGS,
        capi_swe_date_conversion_doc
    },
    {
        "swe_day_of_week",
        capi_swe_day_of_week,
        METH_VARARGS,
        capi_swe_day_of_week_doc
    },
    {
        "swe_deg_midp",
        capi_swe_deg_midp,
        METH_VARARGS,
        capi_swe_deg_midp_doc
    },
    {
        "swe_degnorm",
        capi_swe_degnorm,
        METH_VARARGS,
        capi_swe_degnorm_doc
    },
    {
        "swe_deltat",
        capi_swe_deltat,
        METH_VARARGS,
        capi_swe_deltat_doc
    },
    {
        "swe_deltat_ex",
        capi_swe_deltat_ex,
        METH_VARARGS,
        capi_swe_deltat_ex_doc
    },
    {
        "swe_difcs2n",
        capi_swe_difcs2n,
        METH_VARARGS,
        capi_swe_difcs2n_doc
    },
    {
        "swe_difcsn",
        capi_swe_difcsn,
        METH_VARARGS,
        capi_swe_difcsn_doc
    },
    {
        "swe_difdeg2n",
        capi_swe_difdeg2n,
        METH_VARARGS,
        capi_swe_difdeg2n_doc
    },
    {
        "swe_difdegn",
        capi_swe_difdegn,
        METH_VARARGS,
        capi_swe_difdegn_doc
    },
    {
        "swe_difrad2n",
        capi_swe_difrad2n,
        METH_VARARGS,
        capi_swe_difrad2n_doc
    },
    {
        "swe_fixstar",
        capi_swe_fixstar,
        METH_VARARGS,
        capi_swe_fixstar_doc
    },
    {
        "swe_fixstar2",
        capi_swe_fixstar2,
        METH_VARARGS,
        capi_swe_fixstar2_doc
    },
    {
        "swe_fixstar2_mag",
        capi_swe_fixstar2_mag,
        METH_VARARGS,
        capi_swe_fixstar2_mag_doc
    },
    {
        "swe_fixstar2_ut",
        capi_swe_fixstar2_ut,
        METH_VARARGS,
        capi_swe_fixstar2_ut_doc
    },
    {"swe_fixstar_mag", capi_swe_fixstar_mag, METH_VARARGS, capi_swe_fixstar_mag_doc},
    {"swe_fixstar_ut", capi_swe_fixstar_ut, METH_VARARGS, capi_swe_fixstar_ut_doc},
    {
        "swe_gauquelin_sector",
        capi_swe_gauquelin_sector,
        METH_VARARGS,
        capi_swe_gauquelin_sector_doc
    },
    {
        "swe_get_astro_models",
        capi_swe_get_astro_models,
        METH_VARARGS,
        capi_swe_get_astro_models_doc
    },
    {
        "swe_get_ayanamsa",
        capi_swe_get_ayanamsa,
        METH_VARARGS,
        capi_swe_get_ayanamsa_doc
    },
    {
        "swe_get_ayanamsa_ex",
        capi_swe_get_ayanamsa_ex,
        METH_VARARGS,
        capi_swe_get_ayanamsa_ex_doc
    },
    {
        "swe_get_ayanamsa_ex_ut",
        capi_swe_get_ayanamsa_ex_ut,
        METH_VARARGS,
        capi_swe_get_ayanamsa_ex_ut_doc
    },
    {
        "swe_get_ayanamsa_name",
        capi_swe_get_ayanamsa_name,
        METH_VARARGS,
        capi_swe_get_ayanamsa_name_doc
    },
    {
        "swe_get_ayanamsa_ut",
        capi_swe_get_ayanamsa_ut,
        METH_VARARGS,
        capi_swe_get_ayanamsa_ut_doc
    },
    {
        "swe_get_current_file_data",
        capi_swe_get_current_file_data,
        METH_VARARGS,
        capi_swe_get_current_file_data_doc
    },
    {
        "swe_get_denum",
        capi_swe_get_denum,
        METH_NOARGS,
        capi_swe_get_denum_doc
    },
    {
        "swe_get_library_path",
        capi_swe_get_library_path,
        METH_NOARGS,
        capi_swe_get_library_path_doc
    },
    {
        "swe_get_orbital_elements",
        capi_swe_get_orbital_elements,
        METH_VARARGS,
        capi_swe_get_orbital_elements_doc
    },
    {
        "swe_get_planet_name",
        capi_swe_get_planet_name,
        METH_VARARGS,
        capi_swe_get_planet_name_doc
    },
    {
        "swe_get_tid_acc",
        capi_swe_get_tid_acc,
        METH_NOARGS,
        capi_swe_get_tid_acc_doc
    },
    {
        "swe_heliacal_angle",
        capi_swe_heliacal_angle,
        METH_VARARGS,
        capi_swe_heliacal_angle_doc
    },
    {
        "swe_heliacal_pheno_ut",
        capi_swe_heliacal_pheno_ut,
        METH_VARARGS,
        capi_swe_heliacal_pheno_ut_doc
    },
    {
        "swe_heliacal_ut",
        capi_swe_heliacal_ut,
        METH_VARARGS,
        capi_swe_heliacal_ut_doc
    },
    {
        "swe_helio_cross",
        capi_swe_helio_cross,
        METH_VARARGS,
        capi_swe_helio_cross_doc
    },
    {
        "swe_helio_cross_ut",
        capi_swe_helio_cross_ut,
        METH_VARARGS,
        capi_swe_helio_cross_ut_doc
    },
    {
        "swe_house_name",
        capi_swe_house_name,
        METH_VARARGS,
        capi_swe_house_name_doc
    },
    {
        "swe_house_pos",
        capi_swe_house_pos,
        METH_VARARGS,
        capi_swe_house_pos_doc
    },
    {
        "swe_houses",
        capi_swe_houses,
        METH_VARARGS,
        capi_swe_houses_doc
    },
    {
        "swe_houses_armc",
        capi_swe_houses_armc,
        METH_VARARGS,
        capi_swe_houses_armc_doc
    },
    {
        "swe_houses_armc_ex2",
        capi_swe_houses_armc_ex2,
        METH_VARARGS,
        capi_swe_houses_armc_ex2_doc
    },
    {
        "swe_houses_ex",
        capi_swe_houses_ex,
        METH_VARARGS,
        capi_swe_houses_ex_doc
    },
    {
        "swe_houses_ex2",
        capi_swe_houses_ex2,
        METH_VARARGS,
        capi_swe_houses_ex2_doc
    },
    {
        "swe_jdet_to_utc",
        capi_swe_jdet_to_utc,
        METH_VARARGS,
        capi_swe_jdet_to_utc_doc
    },
    {
        "swe_jdut1_to_utc",
        capi_swe_jdut1_to_utc,
        METH_VARARGS,
        capi_swe_jdut1_to_utc_doc
    },
    {
        "swe_julday",
        capi_swe_julday,
        METH_VARARGS,
        capi_swe_julday_doc
    },
    {
        "swe_lat_to_lmt",
        capi_swe_lat_to_lmt,
        METH_VARARGS,
        capi_swe_lat_to_lmt_doc
    },
    {
        "swe_lmt_to_lat",
        capi_swe_lmt_to_lat,
        METH_VARARGS,
        capi_swe_lmt_to_lat_doc
    },
    {
        "swe_lun_eclipse_how",
        capi_swe_lun_eclipse_how,
        METH_VARARGS,
        capi_swe_lun_eclipse_how_doc
    },
    {
        "swe_lun_eclipse_when",
        capi_swe_lun_eclipse_when,
        METH_VARARGS,
        capi_swe_lun_eclipse_when_doc
    },
    {
        "swe_lun_eclipse_when_loc",
        capi_swe_lun_eclipse_when_loc,
        METH_VARARGS,
        capi_swe_lun_eclipse_when_loc_doc
    },
    {
        "swe_lun_occult_when_glob",
        capi_swe_lun_occult_when_glob,
        METH_VARARGS,
        capi_swe_lun_occult_when_glob_doc
    },
    {
        "swe_lun_occult_when_loc",
        capi_swe_lun_occult_when_loc,
        METH_VARARGS,
        capi_swe_lun_occult_when_loc_doc
    },
    {
        "swe_lun_occult_where",
        capi_swe_lun_occult_where,
        METH_VARARGS,
        capi_swe_lun_occult_where_doc
    },
    {
        "swe_mooncross",
        capi_swe_mooncross,
        METH_VARARGS,
        capi_swe_mooncross_doc
    },
    {
        "swe_mooncross_node",
        capi_swe_mooncross_node,
        METH_VARARGS,
        capi_swe_mooncross_node_doc
    },
    {
        "swe_mooncross_node_ut",
        capi_swe_mooncross_node_ut,
        METH_VARARGS,
        capi_swe_mooncross_node_ut_doc
    },
    {
        "swe_mooncross_ut",
        capi_swe_mooncross_ut,
        METH_VARARGS,
        capi_swe_mooncross_ut_doc
    },
    {
        "swe_nod_aps",
        capi_swe_nod_aps,
        METH_VARARGS,
        capi_swe_nod_aps_doc
    },
    {
        "swe_nod_aps_ut",
        capi_swe_nod_aps_ut,
        METH_VARARGS,
        capi_swe_nod_aps_ut_doc
    },
    {
        "swe_orbit_max_min_true_distance",
        capi_swe_orbit_max_min_true_distance,
        METH_VARARGS,
        capi_swe_orbit_max_min_true_distance_doc
    },
    {
        "swe_pheno",
        capi_swe_pheno,
        METH_VARARGS,
        capi_swe_pheno_doc
    },
    {
        "swe_pheno_ut",
        capi_swe_pheno_ut,
        METH_VARARGS,
        capi_swe_pheno_ut_doc
    },
    {
        "swe_rad_midp",
        capi_swe_rad_midp,
        METH_VARARGS,
        capi_swe_rad_midp_doc
    },
    {
        "swe_radnorm",
        capi_swe_radnorm,
        METH_VARARGS,
        capi_swe_radnorm_doc
    },
    {
        "swe_refrac",
        capi_swe_refrac,
        METH_VARARGS,
        capi_swe_refrac_doc
    },
    {
        "swe_refrac_extended",
        capi_swe_refrac_extended,
        METH_VARARGS,
        capi_swe_refrac_extended_doc
    },
    {
        "swe_revjul",
        capi_swe_revjul,
        METH_VARARGS,
        capi_swe_revjul_doc
    },
    {
        "swe_rise_trans",
        capi_swe_rise_trans,
        METH_VARARGS,
        capi_swe_rise_trans_doc
    },
    {
        "swe_rise_trans_true_hor",
        capi_swe_rise_trans_true_hor,
        METH_VARARGS,
        capi_swe_rise_trans_true_hor_doc
    },
    {
        "swe_set_astro_models",
        capi_swe_set_astro_models,
        METH_VARARGS,
        capi_swe_set_astro_models_doc
    },
    {
        "swe_set_delta_t_userdef",
        capi_swe_set_delta_t_userdef,
        METH_VARARGS,
        capi_swe_set_delta_t_userdef_doc
    },
    {
        "swe_set_ephe_path",
        capi_swe_set_ephe_path,
        METH_VARARGS,
        capi_swe_set_ephe_path_doc
    },
    {
        "swe_set_interpolate_nut",
        capi_swe_set_interpolate_nut,
        METH_VARARGS,
        capi_swe_set_interpolate_nut_doc
    },
    {
        "swe_set_jpl_file",
        capi_swe_set_jpl_file,
        METH_VARARGS,
        capi_swe_set_jpl_file_doc
    },
    {
        "swe_set_lapse_rate",
        capi_swe_set_lapse_rate,
        METH_VARARGS,
        capi_swe_set_lapse_rate_doc
    },
    {
        "swe_set_sid_mode",
        capi_swe_set_sid_mode,
        METH_VARARGS,
        capi_swe_set_sid_mode_doc
    },
    {
        "swe_set_tid_acc",
        capi_swe_set_tid_acc,
        METH_VARARGS,
        capi_swe_set_tid_acc_doc
    },
    {
        "swe_set_topo",
        capi_swe_set_topo,
        METH_VARARGS,
        capi_swe_set_topo_doc
    },
    {
        "swe_sidtime",
        capi_swe_sidtime,
        METH_VARARGS,
        capi_swe_sidtime_doc
    },
    {
        "swe_sidtime0",
        capi_swe_sidtime0,
        METH_VARARGS,
        capi_swe_sidtime0_doc
    },
    {
        "swe_sol_eclipse_how",
        capi_swe_sol_eclipse_how,
        METH_VARARGS,
        capi_swe_sol_eclipse_how_doc
    },
    {
        "swe_sol_eclipse_when_glob",
        capi_swe_sol_eclipse_when_glob,
        METH_VARARGS,
        capi_swe_sol_eclipse_when_glob_doc
    },
    {
        "swe_sol_eclipse_when_loc",
        capi_swe_sol_eclipse_when_loc,
        METH_VARARGS,
        capi_swe_sol_eclipse_when_loc_doc
    },
    {
        "swe_sol_eclipse_where",
        capi_swe_sol_eclipse_where,
        METH_VARARGS,
        capi_swe_sol_eclipse_where_doc
    },
    {
        "swe_solcross",
        capi_swe_solcross,
        METH_VARARGS,
        capi_swe_solcross_doc
    },
    {
        "swe_solcross_ut",
        capi_swe_solcross_ut,
        METH_VARARGS,
        capi_swe_solcross_ut_doc
    },
    {
        "swe_split_deg",
        capi_swe_split_deg,
        METH_VARARGS,
        capi_swe_split_deg_doc
    },
    {
        "swe_time_equ",
        capi_swe_time_equ,
        METH_VARARGS,
        capi_swe_time_equ_doc
    },
    {
        "swe_topo_arcus_visionis",
        capi_swe_topo_arcus_visionis,
        METH_VARARGS,
        capi_swe_topo_arcus_visionis_doc
    },
    {
        "swe_utc_time_zone",
        capi_swe_utc_time_zone,
        METH_VARARGS,
        capi_swe_utc_time_zone_doc
    },
    {
        "swe_utc_to_jd",
        capi_swe_utc_to_jd,
        METH_VARARGS,
        capi_swe_utc_to_jd_doc
    },
    {
        "swe_version",
        capi_swe_version,
        METH_NOARGS,
        capi_swe_version_doc
    },
    {
        "swe_vis_limit_mag",
        capi_swe_vis_limit_mag,
        METH_VARARGS,
        capi_swe_vis_limit_mag_doc
    },
    {NULL, NULL, 0, NULL}
};

static struct PyModuleDef capi_module = {
    PyModuleDef_HEAD_INIT,
    "swisseph.capi",
    capi_module_doc,
    -1,
    capi_methods,
};

PyMODINIT_FUNC
PyInit_capi(void)
{
    PyObject *module = PyModule_Create(&capi_module);

    if (module == NULL) {
        return NULL;
    }
    if (capi_add_constants(module) < 0) {
        Py_DECREF(module);
        return NULL;
    }
    return module;
}
