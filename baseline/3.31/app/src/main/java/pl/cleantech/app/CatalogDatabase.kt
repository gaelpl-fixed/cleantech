package pl.cleantech.app

import android.content.Context
import androidx.room.Dao
import androidx.room.Database
import androidx.room.Entity
import androidx.room.Insert
import androidx.room.Index
import androidx.room.OnConflictStrategy
import androidx.room.PrimaryKey
import androidx.room.Query
import androidx.room.migration.Migration
import androidx.sqlite.db.SupportSQLiteDatabase
import androidx.room.Room
import androidx.room.RoomDatabase
import kotlinx.coroutines.flow.Flow

@Entity(tableName = "machines", indices = [Index(value = ["brand"]), Index(value = ["model"]), Index(value = ["type"]), Index(value = ["productGroup"]) ])
data class MachineEntity(
    @PrimaryKey val machineId: String,
    val brand: String,
    val model: String,
    val type: String,
    val productGroup: String,
    val note: String,
    val variant: String,
    val specsText: String,
    val dataStatus: String,
    val serialNumberFrom: String = "",
    val serialNumberTo: String = ""
)

@Entity(tableName = "parts", indices = [Index(value = ["brand"]), Index(value = ["model"]), Index(value = ["number"]), Index(value = ["category"]), Index(value = ["assembly"]), Index(value = ["variant"]), Index(value = ["serialNumberFrom"]), Index(value = ["serialNumberTo"]) ])
data class PartEntity(
    @PrimaryKey val partId: String,
    val brand: String,
    val model: String,
    val number: String,
    val name: String,
    val status: String,
    val category: String,
    val compatibility: String,
    val assembly: String,
    val recordType: String,
    val variant: String = "",
    val serialNumberFrom: String = "",
    val serialNumberTo: String = "",
    val verificationSource: String = ""
)


@Entity(
    tableName = "compatibility",
    indices = [Index(value = ["machineId"]), Index(value = ["partId"]), Index(value = ["machineId", "partId", "variant", "serialNumberFrom", "serialNumberTo"], unique = true)]
)
data class CompatibilityEntity(
    @PrimaryKey val compatibilityId: String,
    val machineId: String,
    val partId: String,
    val variant: String = "",
    val serialNumberFrom: String = "",
    val serialNumberTo: String = "",
    val assembly: String = "Zespół nieprzypisany",
    val verificationStatus: String = "Do weryfikacji",
    val verificationSource: String = "",
    val note: String = "",
    val diagramPosition: String = ""
)


@Entity(tableName = "machine_image_references", indices = [Index(value = ["machineId"]), Index(value = ["createdAt"]), Index(value = ["viewAngle"]), Index(value = ["imageType", "viewAngle"])])
data class MachineImageReferenceEntity(
    @PrimaryKey val imageId: String,
    val machineId: String,
    val filePath: String,
    val imageType: String = "REFERENCE",
    val labelsText: String = "",
    val ocrText: String = "",
    val note: String = "",
    val createdAt: Long = System.currentTimeMillis(),
    val viewAngle: String = "Widok ogólny",
    val visualHash: String = ""
)


@Entity(tableName = "technical_diagrams", indices = [Index(value = ["machineId"]), Index(value = ["assembly"])])
data class TechnicalDiagramEntity(
    @PrimaryKey val diagramId: String,
    val machineId: String,
    val title: String,
    val assembly: String,
    val filePath: String,
    val source: String = "",
    val createdAt: Long = System.currentTimeMillis()
)

@Entity(tableName = "diagram_markers", indices = [Index(value = ["diagramId"]), Index(value = ["compatibilityId"])])
data class DiagramMarkerEntity(
    @PrimaryKey val markerId: String,
    val diagramId: String,
    val compatibilityId: String,
    val label: String,
    val x: Float,
    val y: Float
)


@Entity(tableName = "service_records", indices = [Index(value = ["machineId"]), Index(value = ["performedAt"]), Index(value = ["category"])])
data class ServiceRecordEntity(
    @PrimaryKey val recordId: String,
    val machineId: String,
    val performedAt: Long,
    val category: String,
    val title: String,
    val description: String,
    val partsNumbers: String = "",
    val meterHours: String = "",
    val cost: String = "",
    val currency: String = "",
    val technician: String = "",
    val nextServiceDate: String = ""
)

@Entity(tableName = "machine_service_state", indices = [Index(value = ["status"])])
data class MachineServiceStateEntity(
    @PrimaryKey val machineId: String,
    val status: String = "Sprawna",
    val nextServiceDate: String = "",
    val serviceIntervalHours: String = "",
    val lastServiceHours: String = "",
    val currentMeterHours: String = "",
    val faultNote: String = "",
    val updatedAt: Long = System.currentTimeMillis()
)


@Entity(tableName = "machine_faults", indices = [Index(value = ["machineId"]), Index(value = ["status"]), Index(value = ["priority"]), Index(value = ["reportedAt"])])
data class MachineFaultEntity(
    @PrimaryKey val faultId: String,
    val machineId: String,
    val reportedAt: Long,
    val title: String,
    val description: String = "",
    val priority: String = "Średni",
    val status: String = "Nowa",
    val resolution: String = "",
    val partsNumbers: String = "",
    val technician: String = ""
)

@Dao
interface CatalogDao {
    @Query("SELECT * FROM machines ORDER BY brand, model")
    fun observeMachines(): Flow<List<MachineEntity>>

    @Query("SELECT * FROM parts ORDER BY brand, model, name")
    fun observeParts(): Flow<List<PartEntity>>

    @Query("SELECT * FROM compatibility ORDER BY machineId, assembly, partId")
    fun observeCompatibility(): Flow<List<CompatibilityEntity>>

    @Query("SELECT * FROM machine_image_references ORDER BY createdAt DESC")
    fun observeMachineImages(): Flow<List<MachineImageReferenceEntity>>

    @Query("SELECT * FROM technical_diagrams ORDER BY createdAt DESC")
    fun observeTechnicalDiagrams(): Flow<List<TechnicalDiagramEntity>>

    @Query("SELECT * FROM diagram_markers ORDER BY label")
    fun observeDiagramMarkers(): Flow<List<DiagramMarkerEntity>>

    @Query("SELECT * FROM service_records ORDER BY performedAt DESC")
    fun observeServiceRecords(): Flow<List<ServiceRecordEntity>>

    @Query("SELECT * FROM machine_service_state ORDER BY machineId")
    fun observeMachineServiceStates(): Flow<List<MachineServiceStateEntity>>

    @Query("SELECT * FROM machine_faults WHERE machineId = :machineId ORDER BY reportedAt DESC")
    fun observeMachineFaults(machineId: String): Flow<List<MachineFaultEntity>>

    @Query("SELECT * FROM machine_faults ORDER BY reportedAt DESC")
    suspend fun allMachineFaults(): List<MachineFaultEntity>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun saveMachineFault(item: MachineFaultEntity)

    @Insert(onConflict = OnConflictStrategy.IGNORE)
    suspend fun importMachineFaultsWithoutOverwrite(items: List<MachineFaultEntity>)

    @Query("DELETE FROM machine_faults WHERE faultId = :faultId")
    suspend fun deleteMachineFault(faultId: String)

    @Query("SELECT * FROM machine_service_state ORDER BY machineId")
    suspend fun allMachineServiceStates(): List<MachineServiceStateEntity>

    @Query("SELECT * FROM machine_service_state WHERE machineId = :machineId LIMIT 1")
    suspend fun findMachineServiceState(machineId: String): MachineServiceStateEntity?

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun saveMachineServiceState(item: MachineServiceStateEntity)

    @Insert(onConflict = OnConflictStrategy.IGNORE)
    suspend fun importMachineServiceStatesWithoutOverwrite(items: List<MachineServiceStateEntity>)

    @Query("SELECT * FROM service_records ORDER BY performedAt DESC")
    suspend fun allServiceRecords(): List<ServiceRecordEntity>

    @Insert(onConflict = OnConflictStrategy.IGNORE)
    suspend fun importServiceRecordsWithoutOverwrite(items: List<ServiceRecordEntity>)

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun saveServiceRecord(item: ServiceRecordEntity)

    @Query("DELETE FROM service_records WHERE recordId = :recordId")
    suspend fun deleteServiceRecord(recordId: String)

    @Query("SELECT * FROM service_records WHERE machineId = :machineId ORDER BY performedAt DESC")
    suspend fun serviceRecordsForMachine(machineId: String): List<ServiceRecordEntity>

    @Query("SELECT * FROM technical_diagrams ORDER BY createdAt DESC")
    suspend fun allTechnicalDiagrams(): List<TechnicalDiagramEntity>

    @Query("SELECT * FROM diagram_markers ORDER BY label")
    suspend fun allDiagramMarkers(): List<DiagramMarkerEntity>

    @Insert(onConflict = OnConflictStrategy.IGNORE)
    suspend fun insertTechnicalDiagramsWithoutOverwrite(items: List<TechnicalDiagramEntity>)

    @Insert(onConflict = OnConflictStrategy.IGNORE)
    suspend fun insertDiagramMarkersWithoutOverwrite(items: List<DiagramMarkerEntity>)

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun saveTechnicalDiagram(item: TechnicalDiagramEntity)

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun saveDiagramMarker(item: DiagramMarkerEntity)

    @Query("DELETE FROM diagram_markers WHERE markerId = :markerId")
    suspend fun deleteDiagramMarker(markerId: String)

    @Query("DELETE FROM diagram_markers WHERE diagramId = :diagramId")
    suspend fun deleteDiagramMarkersForDiagram(diagramId: String)

    @Query("DELETE FROM technical_diagrams WHERE diagramId = :diagramId")
    suspend fun deleteTechnicalDiagram(diagramId: String)

    @Query("SELECT * FROM machine_image_references WHERE machineId = :machineId ORDER BY createdAt DESC")
    suspend fun imagesForMachine(machineId: String): List<MachineImageReferenceEntity>

    @Insert(onConflict = OnConflictStrategy.IGNORE)
    suspend fun insertMachineImageReference(item: MachineImageReferenceEntity)

    @Query("DELETE FROM machine_image_references WHERE imageId = :imageId")
    suspend fun deleteMachineImageReference(imageId: String)

    @Query("DELETE FROM machine_image_references WHERE machineId = :machineId")
    suspend fun deleteMachineImagesForMachine(machineId: String)

    @Query("SELECT * FROM compatibility ORDER BY machineId, assembly, partId")
    suspend fun allCompatibility(): List<CompatibilityEntity>

    @Insert(onConflict = OnConflictStrategy.IGNORE)
    suspend fun insertCompatibilityWithoutOverwrite(items: List<CompatibilityEntity>)

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun saveCompatibility(item: CompatibilityEntity)

    @Query("DELETE FROM compatibility WHERE compatibilityId = :compatibilityId")
    suspend fun deleteCompatibility(compatibilityId: String)

    @Query("DELETE FROM compatibility WHERE machineId = :machineId")
    suspend fun deleteCompatibilityForMachine(machineId: String)

    @Query("DELETE FROM compatibility WHERE partId = :partId")
    suspend fun deleteCompatibilityForPart(partId: String)

    @Query("SELECT * FROM machines ORDER BY brand, model")
    suspend fun allMachines(): List<MachineEntity>

    @Query("SELECT * FROM parts ORDER BY brand, model, name")
    suspend fun allParts(): List<PartEntity>

    @Query("SELECT COUNT(*) FROM machines")
    suspend fun machineCount(): Int

    @Query("SELECT COUNT(*) FROM parts")
    suspend fun partCount(): Int

    @Query("SELECT * FROM parts WHERE number = :number LIMIT 1")
    suspend fun findPartByNumber(number: String): PartEntity?

    @Query("SELECT * FROM parts WHERE partId = :partId LIMIT 1")
    suspend fun findPartById(partId: String): PartEntity?

    @Query("SELECT * FROM machines WHERE machineId = :machineId LIMIT 1")
    suspend fun findMachine(machineId: String): MachineEntity?

    @Query("SELECT * FROM compatibility WHERE compatibilityId = :compatibilityId LIMIT 1")
    suspend fun findCompatibility(compatibilityId: String): CompatibilityEntity?

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertMachines(items: List<MachineEntity>)

    @Insert(onConflict = OnConflictStrategy.IGNORE)
    suspend fun importMachinesWithoutOverwrite(items: List<MachineEntity>)

    @Insert(onConflict = OnConflictStrategy.IGNORE)
    suspend fun importPartsWithoutOverwrite(items: List<PartEntity>)

    @Insert(onConflict = OnConflictStrategy.IGNORE)
    suspend fun insertMissingMachines(items: List<MachineEntity>)

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertParts(items: List<PartEntity>)

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun saveMachine(item: MachineEntity)

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun savePart(item: PartEntity)

    @Query("DELETE FROM parts WHERE partId = :partId")
    suspend fun deletePart(partId: String)

    @Query("DELETE FROM machines WHERE machineId = :machineId")
    suspend fun deleteMachine(machineId: String)
}

@Database(entities = [MachineEntity::class, PartEntity::class, CompatibilityEntity::class, MachineImageReferenceEntity::class, TechnicalDiagramEntity::class, DiagramMarkerEntity::class, ServiceRecordEntity::class, MachineServiceStateEntity::class, MachineFaultEntity::class], version = 12, exportSchema = true)
abstract class CatalogDatabase : RoomDatabase() {
    abstract fun catalogDao(): CatalogDao

    companion object {
        private val MIGRATION_1_2 = object : Migration(1, 2) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("ALTER TABLE machines ADD COLUMN productGroup TEXT NOT NULL DEFAULT 'Szorowarki'")
                db.execSQL("UPDATE machines SET productGroup = CASE WHEN lower(model) LIKE '%sweep%' OR lower(model) LIKE '%zamiat%' THEN 'Zamiatarki' WHEN lower(model) LIKE '%fm%' OR lower(model) LIKE '%single%' OR lower(model) LIKE '%polish%' THEN 'Polerki / maszyny jednotarczowe' WHEN lower(model) LIKE '%vacuum%' OR lower(model) LIKE '%odkurz%' THEN 'Odkurzacze' ELSE 'Szorowarki' END")
            }
        }
        private val MIGRATION_2_3 = object : Migration(2, 3) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("ALTER TABLE machines ADD COLUMN serialNumberFrom TEXT NOT NULL DEFAULT ''")
                db.execSQL("ALTER TABLE machines ADD COLUMN serialNumberTo TEXT NOT NULL DEFAULT ''")
                db.execSQL("ALTER TABLE parts ADD COLUMN variant TEXT NOT NULL DEFAULT ''")
                db.execSQL("ALTER TABLE parts ADD COLUMN serialNumberFrom TEXT NOT NULL DEFAULT ''")
                db.execSQL("ALTER TABLE parts ADD COLUMN serialNumberTo TEXT NOT NULL DEFAULT ''")
                db.execSQL("ALTER TABLE parts ADD COLUMN verificationSource TEXT NOT NULL DEFAULT ''")
                db.execSQL("CREATE INDEX IF NOT EXISTS index_parts_variant ON parts(variant)")
                db.execSQL("CREATE INDEX IF NOT EXISTS index_parts_serialNumberFrom ON parts(serialNumberFrom)")
                db.execSQL("CREATE INDEX IF NOT EXISTS index_parts_serialNumberTo ON parts(serialNumberTo)")
            }
        }
        private val MIGRATION_3_4 = object : Migration(3, 4) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("CREATE TABLE IF NOT EXISTS compatibility (compatibilityId TEXT NOT NULL, machineId TEXT NOT NULL, partId TEXT NOT NULL, variant TEXT NOT NULL DEFAULT '', serialNumberFrom TEXT NOT NULL DEFAULT '', serialNumberTo TEXT NOT NULL DEFAULT '', assembly TEXT NOT NULL DEFAULT 'Zespół nieprzypisany', verificationStatus TEXT NOT NULL DEFAULT 'Do weryfikacji', verificationSource TEXT NOT NULL DEFAULT '', note TEXT NOT NULL DEFAULT '', PRIMARY KEY(compatibilityId))")
                db.execSQL("CREATE INDEX IF NOT EXISTS index_compatibility_machineId ON compatibility(machineId)")
                db.execSQL("CREATE INDEX IF NOT EXISTS index_compatibility_partId ON compatibility(partId)")
                db.execSQL("CREATE UNIQUE INDEX IF NOT EXISTS index_compatibility_machineId_partId_variant_serialNumberFrom_serialNumberTo ON compatibility(machineId, partId, variant, serialNumberFrom, serialNumberTo)")
            }
        }
        private val MIGRATION_4_5 = object : Migration(4, 5) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("CREATE TABLE IF NOT EXISTS machine_image_references (imageId TEXT NOT NULL, machineId TEXT NOT NULL, filePath TEXT NOT NULL, imageType TEXT NOT NULL DEFAULT 'REFERENCE', labelsText TEXT NOT NULL DEFAULT '', ocrText TEXT NOT NULL DEFAULT '', note TEXT NOT NULL DEFAULT '', createdAt INTEGER NOT NULL, PRIMARY KEY(imageId))")
                db.execSQL("CREATE INDEX IF NOT EXISTS index_machine_image_references_machineId ON machine_image_references(machineId)")
                db.execSQL("CREATE INDEX IF NOT EXISTS index_machine_image_references_createdAt ON machine_image_references(createdAt)")
            }
        }
        private val MIGRATION_5_6 = object : Migration(5, 6) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("ALTER TABLE machine_image_references ADD COLUMN viewAngle TEXT NOT NULL DEFAULT 'Widok ogólny'")
                db.execSQL("CREATE INDEX IF NOT EXISTS index_machine_image_references_viewAngle ON machine_image_references(viewAngle)")
            }
        }
        private val MIGRATION_6_7 = object : Migration(6, 7) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("ALTER TABLE machine_image_references ADD COLUMN visualHash TEXT NOT NULL DEFAULT ''")
                db.execSQL("CREATE INDEX IF NOT EXISTS index_machine_image_references_imageType_viewAngle ON machine_image_references(imageType, viewAngle)")
            }
        }
        private val MIGRATION_7_8 = object : Migration(7, 8) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("ALTER TABLE compatibility ADD COLUMN diagramPosition TEXT NOT NULL DEFAULT ''")
            }
        }
        private val MIGRATION_8_9 = object : Migration(8, 9) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("CREATE TABLE IF NOT EXISTS technical_diagrams (diagramId TEXT NOT NULL, machineId TEXT NOT NULL, title TEXT NOT NULL, assembly TEXT NOT NULL, filePath TEXT NOT NULL, source TEXT NOT NULL, createdAt INTEGER NOT NULL, PRIMARY KEY(diagramId))")
                db.execSQL("CREATE INDEX IF NOT EXISTS index_technical_diagrams_machineId ON technical_diagrams(machineId)")
                db.execSQL("CREATE INDEX IF NOT EXISTS index_technical_diagrams_assembly ON technical_diagrams(assembly)")
                db.execSQL("CREATE TABLE IF NOT EXISTS diagram_markers (markerId TEXT NOT NULL, diagramId TEXT NOT NULL, compatibilityId TEXT NOT NULL, label TEXT NOT NULL, x REAL NOT NULL, y REAL NOT NULL, PRIMARY KEY(markerId))")
                db.execSQL("CREATE INDEX IF NOT EXISTS index_diagram_markers_diagramId ON diagram_markers(diagramId)")
                db.execSQL("CREATE INDEX IF NOT EXISTS index_diagram_markers_compatibilityId ON diagram_markers(compatibilityId)")
            }
        }
        private val MIGRATION_9_10 = object : Migration(9, 10) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("CREATE TABLE IF NOT EXISTS service_records (recordId TEXT NOT NULL, machineId TEXT NOT NULL, performedAt INTEGER NOT NULL, category TEXT NOT NULL, title TEXT NOT NULL, description TEXT NOT NULL, partsNumbers TEXT NOT NULL, meterHours TEXT NOT NULL, cost TEXT NOT NULL, technician TEXT NOT NULL, nextServiceDate TEXT NOT NULL, PRIMARY KEY(recordId))")
                db.execSQL("CREATE INDEX IF NOT EXISTS index_service_records_machineId ON service_records(machineId)")
                db.execSQL("CREATE INDEX IF NOT EXISTS index_service_records_performedAt ON service_records(performedAt)")
                db.execSQL("CREATE INDEX IF NOT EXISTS index_service_records_category ON service_records(category)")
            }
        }
        private val MIGRATION_10_11 = object : Migration(10, 11) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("CREATE TABLE IF NOT EXISTS machine_service_state (machineId TEXT NOT NULL, status TEXT NOT NULL, nextServiceDate TEXT NOT NULL, serviceIntervalHours TEXT NOT NULL, lastServiceHours TEXT NOT NULL, currentMeterHours TEXT NOT NULL, faultNote TEXT NOT NULL, updatedAt INTEGER NOT NULL, PRIMARY KEY(machineId))")
                db.execSQL("CREATE INDEX IF NOT EXISTS index_machine_service_state_status ON machine_service_state(status)")
            }
        }
        private val MIGRATION_11_12 = object : Migration(11, 12) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("ALTER TABLE service_records ADD COLUMN currency TEXT NOT NULL DEFAULT ''")
                db.execSQL("CREATE TABLE IF NOT EXISTS machine_faults (faultId TEXT NOT NULL, machineId TEXT NOT NULL, reportedAt INTEGER NOT NULL, title TEXT NOT NULL, description TEXT NOT NULL, priority TEXT NOT NULL, status TEXT NOT NULL, resolution TEXT NOT NULL, partsNumbers TEXT NOT NULL, technician TEXT NOT NULL, PRIMARY KEY(faultId))")
                db.execSQL("CREATE INDEX IF NOT EXISTS index_machine_faults_machineId ON machine_faults(machineId)")
                db.execSQL("CREATE INDEX IF NOT EXISTS index_machine_faults_status ON machine_faults(status)")
                db.execSQL("CREATE INDEX IF NOT EXISTS index_machine_faults_priority ON machine_faults(priority)")
                db.execSQL("CREATE INDEX IF NOT EXISTS index_machine_faults_reportedAt ON machine_faults(reportedAt)")
            }
        }
        @Volatile private var INSTANCE: CatalogDatabase? = null

        fun get(context: Context): CatalogDatabase = INSTANCE ?: synchronized(this) {
            INSTANCE ?: Room.databaseBuilder(
                context.applicationContext,
                CatalogDatabase::class.java,
                "aml_cleantech_catalog.db"
            ).addMigrations(MIGRATION_1_2, MIGRATION_2_3, MIGRATION_3_4, MIGRATION_4_5, MIGRATION_5_6, MIGRATION_6_7, MIGRATION_7_8, MIGRATION_8_9, MIGRATION_9_10, MIGRATION_10_11, MIGRATION_11_12).build().also { INSTANCE = it }
        }
    }
}
