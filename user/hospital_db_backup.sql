--
-- PostgreSQL database dump
--

\restrict S0Nl3CQmGMhhOBIp9f54PjIdCHVIF3SUUpscYuvBtKEDFZDxaqplj3SkzlfLJTi

-- Dumped from database version 16.15 (Ubuntu 16.15-0ubuntu0.24.04.1)
-- Dumped by pg_dump version 16.15 (Ubuntu 16.15-0ubuntu0.24.04.1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: patients; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.patients (
    p_num integer NOT NULL,
    name character varying(50),
    gender character(1),
    age integer,
    blood_type character varying(10),
    height real,
    weight real,
    disease character varying(100),
    meds character varying(100)
);


ALTER TABLE public.patients OWNER TO postgres;

--
-- Data for Name: patients; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.patients (p_num, name, gender, age, blood_type, height, weight, disease, meds) FROM stdin;
2	pikachu	M	26	Rh+ A	30	20	none	none
3	green	M	26	Rh+ A	36	32	none	none
5	apple	M	26	Rh+ A	23	23	none	none
\.


--
-- Name: patients patients_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.patients
    ADD CONSTRAINT patients_pkey PRIMARY KEY (p_num);


--
-- PostgreSQL database dump complete
--

\unrestrict S0Nl3CQmGMhhOBIp9f54PjIdCHVIF3SUUpscYuvBtKEDFZDxaqplj3SkzlfLJTi

