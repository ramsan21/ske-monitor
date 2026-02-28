const { Document, Packer, Paragraph, TextRun, AlignmentType, TabStopType, TabStopPosition, HeadingLevel } = require('docx');
const fs = require('fs');

const doc = new Document({
  styles: {
    default: {
      document: {
        run: { font: "Calibri", size: 22 } // 11pt
      }
    },
    paragraphStyles: [
      {
        id: "Heading1",
        name: "Heading 1",
        basedOn: "Normal",
        next: "Normal",
        quickFormat: true,
        run: { size: 28, bold: true, font: "Calibri", color: "1F497D" },
        paragraph: { spacing: { before: 240, after: 120 }, outlineLevel: 0, border: { bottom: { color: "1F497D", space: 1, style: "single", size: 6 } } }
      },
      {
        id: "Heading2",
        name: "Heading 2",
        basedOn: "Normal",
        next: "Normal",
        quickFormat: true,
        run: { size: 24, bold: true, font: "Calibri", color: "1F497D" },
        paragraph: { spacing: { before: 120, after: 60 }, outlineLevel: 1 }
      }
    ]
  },
  sections: [{
    properties: {
      page: {
        margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 }
      }
    },
    children: [
      // Header
      new Paragraph({
        children: [
          new TextRun({
            text: "Sirisha Uppalapathi",
            bold: true,
            size: 32
          })
        ],
        alignment: AlignmentType.CENTER,
        spacing: { after: 0 }
      }),
      new Paragraph({
        children: [
          new TextRun({
            text: "SAP SuccessFactors Consultant | Time Management (PT) Module Specialist",
            italics: true,
            size: 22
          })
        ],
        alignment: AlignmentType.CENTER,
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [
          new TextRun("ramsiri2127@gmail.com | +65-91688692 | Singapore | Singapore PR")
        ],
        alignment: AlignmentType.CENTER,
        spacing: { after: 240 }
      }),

      // OBJECTIVE
      new Paragraph({
        heading: HeadingLevel.HEADING_1,
        children: [new TextRun("OBJECTIVE")],
        spacing: { before: 0, after: 120 }
      }),
      new Paragraph({
        children: [
          new TextRun("To secure a SAP SuccessFactors Time Management (PT) Consultant role where my expertise in designing, configuring, and implementing Time Management modules drives measurable operational efficiency, compliance, and customer satisfaction.")
        ],
        spacing: { after: 240 }
      }),

      // PROFESSIONAL SUMMARY
      new Paragraph({
        heading: HeadingLevel.HEADING_1,
        children: [new TextRun("PROFESSIONAL SUMMARY")],
        spacing: { before: 0, after: 120 }
      }),
      new Paragraph({
        children: [
          new TextRun("SAP SuccessFactors Consultant with 4+ years of hands-on experience in full-cycle implementation and support across Employee Central, Time Off & Accruals, Time Management (PT), LMS, Onboarding 2.0, and Payroll Integration. Specialized expertise in leading design, configuration, and implementation of SAP Time Management modules including Work Schedules, Break Schedules, Public Holidays, Absence/Attendance Types, Quotas, and Time Evaluation Schemas. Proven track record in problem-solving, technical design specification development, comprehensive testing, and change management. Skilled in requirements gathering, configuration management, UAT coordination, and system documentation. Backed by 3+ years of SAP BASIS experience and strong background in enterprise HR technology solutions.")
        ],
        spacing: { after: 240 }
      }),

      // SAP SUCCESSFACTORS MODULE EXPERTISE
      new Paragraph({
        heading: HeadingLevel.HEADING_1,
        children: [new TextRun("SAP SUCCESSFACTORS MODULE EXPERTISE")],
        spacing: { before: 0, after: 120 }
      }),
      new Paragraph({
        children: [
          new TextRun({
            text: "Time Management (PT) • ",
            bold: true
          }),
          new TextRun("Work Schedules • Break Schedules • Public Holidays • Absence/Attendance Types & Quotas • Time Evaluation Schemas & Rules • "),
          new TextRun({
            text: "Employee Central (EC) • ",
            bold: true
          }),
          new TextRun("Time Off & Accruals • LMS • Onboarding 2.0 • Canvas / ORD Reporting • Performance & Goals (PMGM) • Recruiting Management (RCM) • Compensation & Variable Pay • Benefits Administration • Payroll Integration & Replication • Workforce Analytics (WFA)")
        ],
        spacing: { after: 240 }
      }),

      // CORE COMPETENCIES
      new Paragraph({
        heading: HeadingLevel.HEADING_1,
        children: [new TextRun("CORE COMPETENCIES")],
        spacing: { before: 0, after: 120 }
      }),
      new Paragraph({
        children: [
          new TextRun("Technical Design Specification Development | Configuration Management | System Problem Investigation & Resolution | Change Management & Configuration Controls | Work-around & Alternative Solution Development | Resource & Cost Estimation | Requirements Gathering & Analysis | Configuration & Business Rules | UAT & Integration Testing | Data Migration & Import | Stakeholder Collaboration | AMS / 24-7 Support | End-User Training | Compliance & Audit Support | System Documentation | Test Package Development & Execution")
        ],
        spacing: { after: 240 }
      }),

      // PROFESSIONAL EXPERIENCE
      new Paragraph({
        heading: HeadingLevel.HEADING_1,
        children: [new TextRun("PROFESSIONAL EXPERIENCE")],
        spacing: { before: 0, after: 120 }
      }),

      // Synapxe Position
      new Paragraph({
        children: [
          new TextRun({
            text: "Synapxe, Singapore | SAP SuccessFactors Functional Consultant",
            bold: true
          })
        ],
        spacing: { after: 0 }
      }),
      new Paragraph({
        children: [
          new TextRun({
            text: "July 2023 – July 2025",
            italics: true
          })
        ],
        spacing: { after: 0 }
      }),
      new Paragraph({
        children: [
          new TextRun({
            text: "Modules: ",
            bold: true
          }),
          new TextRun("Employee Central (EC), Time Off & Accruals, Time Management (PT), LMS, Onboarding 2.0, Canvas Reporting (ORD), Benefits Administration, Payroll Integration")
        ],
        spacing: { after: 120 }
      }),

      // PT Module Bullets
      new Paragraph({
        children: [new TextRun("Time Management (PT) Module Design & Configuration:")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("Designed and implemented Work Schedules with multiple shift patterns, considering employee classifications and operational requirements for accurate time tracking and attendance management.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("Configured Break Schedules and rules to align with organizational policies, ensuring accurate recording and compliance with labor regulations across different employment types.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("Set up Public Holidays calendar with country-specific and regional variations, coordinated with time evaluation rules to ensure correct payroll processing and attendance calculations.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("Configured Absence/Attendance Types and Quotas for multiple employee groups (permanent, contractors, interns), ensuring alignment with organizational leave policies and compliance standards.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("Developed Time Evaluation Schemas and Rules to calculate working time, overtime, and leave deductions; validated against business logic and payroll requirements.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),

      // Problem Investigation & Resolution
      new Paragraph({
        children: [new TextRun("Problem Investigation, Diagnosis & Resolution:")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("Investigated and resolved all reported Time Management, Time Off, and Employee Central errors by analyzing data logs, job histories, workflows, and business rule configurations.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("Proposed effective work-arounds and alternative solutions when standard configurations could not meet customer requirements; oversaw solution selection and estimated resources/costs required for implementation.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("Coordinated issue resolution with stakeholders, ensuring timely communication and minimal business impact during troubleshooting activities.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),

      // Configuration Management
      new Paragraph({
        children: [new TextRun("Configuration Management & Change Control:")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("Managed changes to configurable items including configuration planning, identification, control, and audits to maintain system integrity and traceability.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("Developed and maintained detailed technical design specifications; translated business requirements into system configurations and specifications for development and testing teams.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("Prepared and maintained up-to-date system documentation including configuration details, workflow diagrams, business rule documentation, and user guides.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),

      // Testing & UAT
      new Paragraph({
        children: [new TextRun("Testing, Validation & UAT:")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("Developed comprehensive test packages covering all PT module configurations, time evaluation scenarios, edge cases, and integration points with EC and Payroll modules.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("Executed test cases, documented test results, and tracked defects to ensure quality of deliverables prior to UAT handover; conducted pre- and post-accrual validation checks to verify accuracy and compliance.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("Conducted review and integration testing to ensure seamless data flow between Time Management, Employee Central, and Payroll modules; validated correct calculation and posting of work time, overtime, and leave.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("Participated in UAT testing and validation for new configurations and time account setups; aligned findings with business rules and regulatory compliance requirements.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),

      // Time Off & Additional Responsibilities
      new Paragraph({
        children: [new TextRun("Periodic Entitlement Processing (PEP) & Time Off Management:")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("Led year-end PEP cycles to ensure accurate leave quota carry-forwards and resets across all employee groups — permanent staff, contractors, and multiple intern cohorts.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("Configured and validated accrual calendars for permanent, contract, and intern employment types, aligning all entitlements with organizational leave policies and time evaluation rules.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("Designed and implemented custom leave calendars for specialized entitlement types (Hospitalization Leave, Medical Leave, Off-in-Lieu), tailored to internship programs and academic institution tie-ups.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),

      // Reporting & Documentation
      new Paragraph({
        children: [new TextRun("Reporting, Documentation & Customer Satisfaction:")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("Built and customized Canvas (ORD) reports across EC, Time Off, and Time Management modules; automated scheduled reporting (weekly/monthly/quarterly) for payroll processing, compliance audits, and leadership insights.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("Maintained full employee lifecycle data and time tracking records; ensured data integrity, audit readiness, and compliance with organizational standards and regulatory requirements.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("Provided end-user support and training on Time Management navigation, time entry procedures, approval workflows, and report access; ensured overall customer satisfaction through responsive support and documentation.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 240 }
      }),

      // Helius Position
      new Paragraph({
        children: [
          new TextRun({
            text: "Helius Technologies Pte Ltd (Client: Accenture), Singapore | SAP SuccessFactors Consultant",
            bold: true
          })
        ],
        spacing: { after: 0 }
      }),
      new Paragraph({
        children: [
          new TextRun({
            text: "Oct 2021 – Dec 2022",
            italics: true
          })
        ],
        spacing: { after: 0 }
      }),
      new Paragraph({
        children: [
          new TextRun({
            text: "Modules: ",
            bold: true
          }),
          new TextRun("EC Core, Payroll, Time Off, Recruiting Management (RCM), LMS, Performance & Goals (PMGM)")
        ],
        spacing: { after: 120 }
      }),
      new Paragraph({
        children: [new TextRun("Full-Cycle Implementation: Implemented SuccessFactors modules (EC Core, Payroll, Time Off, Recruiting, LMS) using SAP Active Methodology across multiple go-live countries — from blueprint through hypercare.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("AMS / SME Support: Served as Subject Matter Expert on AMS engagement, delivering 24/7 end-to-end functional support covering configuration, issue resolution, and change request management.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("Employee Central Configuration: Configured data models, foundation objects, business rules, workflows, and picklists per client HR requirements.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("Delivered hypercare support and post-release testing for live country deployments, ensuring stability and business continuity post go-live.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 240 }
      }),

      // Continental Position
      new Paragraph({
        children: [
          new TextRun({
            text: "Continental Technology Solutions (Client: NCS), Singapore | SAP Functional Support Analyst",
            bold: true
          })
        ],
        spacing: { after: 0 }
      }),
      new Paragraph({
        children: [
          new TextRun({
            text: "July 2020 – May 2021",
            italics: true
          })
        ],
        spacing: { after: 0 }
      }),
      new Paragraph({
        children: [
          new TextRun({
            text: "Modules: ",
            bold: true
          }),
          new TextRun("Role-Based Permissions (RBP), System Administration")
        ],
        spacing: { after: 120 }
      }),
      new Paragraph({
        children: [new TextRun("RBP Configuration: Resolved configuration tickets related to Role-Based Permissions in SAP SuccessFactors, supporting access control, user governance, and security compliance.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 240 }
      }),

      // HCL Position
      new Paragraph({
        children: [
          new TextRun({
            text: "HCL / PCCW (Client: JTC), Singapore | SAP BASIS Consultant",
            bold: true
          })
        ],
        spacing: { after: 0 }
      }),
      new Paragraph({
        children: [
          new TextRun({
            text: "April 2018 – April 2020",
            italics: true
          })
        ],
        spacing: { after: 120 }
      }),
      new Paragraph({
        children: [new TextRun("Administered SAP landscape: system monitoring, performance tuning, transport management, client copy/refresh, patch/upgrade management, and license administration.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("Led end-to-end Major Incident (P1/P2) resolution and root cause analysis; maintained SLA compliance across incident, problem, and change management streams.")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 240 }
      }),

      // EDUCATION
      new Paragraph({
        heading: HeadingLevel.HEADING_1,
        children: [new TextRun("EDUCATION")],
        spacing: { before: 0, after: 120 }
      }),
      new Paragraph({
        children: [
          new TextRun("Bachelor of Commerce (Computers), Osmania University, Andhra Pradesh, India — 2009")
        ],
        spacing: { after: 240 }
      }),

      // CERTIFICATIONS
      new Paragraph({
        heading: HeadingLevel.HEADING_1,
        children: [new TextRun("CERTIFICATIONS")],
        spacing: { before: 0, after: 120 }
      }),
      new Paragraph({
        children: [new TextRun("SAP Certified Application Associate – SAP SuccessFactors Employee Central")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun("ITIL Foundation Certificate in IT Service Management")],
        numbering: { reference: "bullets", level: 0 },
        spacing: { after: 240 }
      }),

      // TECHNICAL SKILLS
      new Paragraph({
        heading: HeadingLevel.HEADING_1,
        children: [new TextRun("TECHNICAL SKILLS")],
        spacing: { before: 0, after: 120 }
      }),
      new Paragraph({
        children: [
          new TextRun({
            text: "SF PT Modules: ",
            bold: true
          }),
          new TextRun("Work Schedules, Break Schedules, Public Holidays, Absence/Attendance Types, Quotas, Time Evaluation Schemas & Rules, Employee Central (EC), Time Off & Accruals, LMS, Onboarding 2.0, Canvas/ORD Reporting")
        ],
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [
          new TextRun({
            text: "SF Configuration: ",
            bold: true
          }),
          new TextRun("Data Models, Business Rules, Workflows, Configuration Management, Time Evaluation Rules, Work Schedule Rules, Break Rules, Accrual Calendars, Canvas Reports, Role-Based Permissions (RBP)")
        ],
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [
          new TextRun({
            text: "SAP Platforms: ",
            bold: true
          }),
          new TextRun("SAP SuccessFactors, SAP BASIS, SAP Solution Manager")
        ],
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [
          new TextRun({
            text: "Core Competencies: ",
            bold: true
          }),
          new TextRun("Technical Design, Configuration Management, Problem Solving, Change Management, Testing & Validation, UAT Coordination, System Documentation, Data Migration, Stakeholder Management")
        ],
        spacing: { after: 240 }
      }),

      // LANGUAGES
      new Paragraph({
        heading: HeadingLevel.HEADING_1,
        children: [new TextRun("ADDITIONAL INFORMATION")],
        spacing: { before: 0, after: 120 }
      }),
      new Paragraph({
        children: [
          new TextRun({
            text: "Languages: ",
            bold: true
          }),
          new TextRun("English, Hindi, Telugu  |  "),
          new TextRun({
            text: "Nationality: ",
            bold: true
          }),
          new TextRun("Indian  |  "),
          new TextRun({
            text: "Status: ",
            bold: true
          }),
          new TextRun("Singapore Permanent Resident")
        ],
        spacing: { after: 0 }
      })
    ]
  }],
  numbering: {
    config: [
      {
        reference: "bullets",
        levels: [
          {
            level: 0,
            format: "bullet",
            text: "•",
            alignment: "left",
            style: {
              paragraph: {
                indent: { left: 720, hanging: 360 }
              }
            }
          }
        ]
      }
    ]
  }
});

Packer.toBuffer(doc).then(buffer => {
  fs.writeFileSync("/sessions/sleepy-lucid-galileo/mnt/Projects/Sirisha_Resume_Updated_PT.docx", buffer);
  console.log("Resume created successfully: Sirisha_Resume_Updated_PT.docx");
});
